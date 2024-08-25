import logging
from datetime import datetime

from core.utils.api_utils import text_to_vector
from extensions.ext_database import db
from models.pipline.generator import GeneratorModel
from services.storage.es_service import ESService

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

query = {
    "query": {
        "script_score": {
            "query": {
                "bool": {
                    "must_not": {
                        "ids": {
                            "values": []
                        }
                    }
                }
            },
            "script": {
                "source": "cosineSimilarity(params.query_vector, 'vector_field') + 1.0",
                "params": {"query_vector": ""}
            }
        }
    },
    "size": 1,
    "sort": [
        {"_score": {"order": "desc"}}
    ]
}


class MatchService:

    @staticmethod
    def match(input_text_list,param_db):
        es = ESService()

        for idx, text in enumerate(input_text_list):
            # 转换
            vector = text_to_vector(text)
            query['query']['script_score']['script']['params']['query_vector'] = vector
            # 相似度匹配
            result = es.search(query)
            # id去重
            query['query']['script_score']['query']['bool']['must_not']['ids']['values'].append(result['_id'])
            # 数据库更新
            param_db['number']=idx+1
            param_db['sub_text']=text
            param_db['match_file']=result['_source']['path']
            param_db['created_at']=datetime.now()
            param_db['status']="matched"
            MatchService.write_create_history(param_db)

        query['query']['script_score']['query']['bool']['must_not']['ids']['values'] = []



    @staticmethod
    def write_create_history(param_db: dict):
        generator = GeneratorModel(
            task_id=param_db.get('task_id'),
            number=param_db.get('number'),
            sub_text=param_db.get('sub_text'),
            match_file=param_db.get('match_file'),
            status=param_db.get('status'),
            created_at=param_db.get('create_at'),
            updated_at=datetime.now(),
            error=param_db.get('error'),
        )
        db.session.add(generator)
        db.session.commit()

