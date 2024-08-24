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
    def match(input_text_list,lang):
        matches = {}
        es = ESService()
        for idx, text in enumerate(input_text_list):
            # 转换
            vector = text_to_vector(text)
            query['query']['script_score']['script']['params']['query_vector'] = vector
            result = es.search(query)
            query['query']['script_score']['query']['bool']['must_not']['ids']['values'].append(result['_id'])
            # 相似度匹配
            logger.info(query['query']['script_score']['query']['bool']['must_not']['ids']['values'])
            matches[str(idx + 1)] = {'path': result['_source']['path'], 'description': text}
            logger.info(matches[str(idx + 1)])
        query['query']['script_score']['query']['bool']['must_not']['ids']['values'] = []
        return matches

    @staticmethod
    def write_create_history(param_db: dict):
        generator = GeneratorModel(
            zh_matches=param_db.get('zh_matches'),
            en_matches=param_db.get('en_matches'),
            error=param_db.get('error'),
            status=param_db.get('status'),
            created_at=param_db.get('create_at'),
            updated_at=datetime.now()
        )
        db.session.add(generator)
        db.session.commit()

        return generator.id
