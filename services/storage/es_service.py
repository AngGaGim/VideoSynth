import json

# from core.errors.generator_error import  GeneratorRequestError
from elasticsearch import Elasticsearch
import os
import logging


logger=logging.getLogger(__name__)
logger.setLevel(logging.INFO)

host=os.getenv('ES_HOST')
port=int(os.getenv('ES_PORT'))
#
# host='127.0.0.1'
# port=9202

mapping={
    "mappings": {
        "properties": {
            "vector_field": {
                "type": "dense_vector",
                "dims": 1536
            },
            "path": {
                "type": "keyword"
            },
            "en_description": {
                "type": "text"
            },
            "zh_description": {
                "type": "text"
            }
        }
    }
}

class ESService():
    def __init__(self):
        self.client=Elasticsearch(
        [
            {'host':host,'port':port,'scheme':'http'}
        ]
        )

        self.index_name="video_index"


        # if not self.client.ping():
        #     raise GeneratorRequestError(description='elasticsearch connection error')
        if not self.client.indices.exists(index=self.index_name):
            self.client.indices.create(index=self.index_name, body=mapping)

    def write_data(self,index,doc):
        # mapping = json.load(
        #     open(os.path.join(os.getcwd(), 'core/es/config/mapping.json'), 'r', encoding='utf-8'))
        self.client.index(index=self.index_name,id=index,body=doc)

    def search(self,query):
        result=self.client.search(index=self.index_name,body=query)
        print(result)
        return result['hits']['hits'][0]


# if __name__ == '__main__':
#     es=ESService()
#     all_indexes = [index for index in es.client.indices.get_alias().keys() if not index.startswith('.')]
#     print(all_indexes)
#     result=es.search(query={"query": {"match_all": {}}})
#     print(result)
# 删除索引
#     es.client.indices.delete(index='video_index')
#     all_indexes = [index for index in es.client.indices.get_alias().keys() if not index.startswith('.')]
#     print(all_indexes)