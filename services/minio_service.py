import json
import os
import time
from contextlib import contextmanager
from io import BytesIO
from queue import Empty, Queue
from urllib.parse import quote
from minio import Minio
from libs.helper import str_to_bool
import logging
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

class MinioConnectionPool:

    def __init__(self, max_connections=10):

        self.max_connections = max_connections
        self.connections = Queue(maxsize=max_connections)
        self.host = f"{os.getenv('MINIO_URL')}:{int(os.getenv('MINIO_PORT'))}"
        self.access_key = os.getenv("MINIO_USER")
        self.secret_key = os.getenv("MINIO_PASSWORD")
        self.secure = str_to_bool(os.getenv("MINIO_SSL", "false"))
        self.public_url_prefix = os.getenv("MINIO_PUBLIC_URL_PREFIX")

    def get_connection(self):
        try:
            return self.connections.get_nowait()
        except Empty:
            return self._create_connection()

    def _create_connection(self):
        return Minio(
            self.host,
            access_key=self.access_key,
            secret_key=self.secret_key,
            secure=self.secure
        )

    def release_connection(self, conn):
        if self.connections.qsize() < self.max_connections:
            self.connections.put(conn)
        else:
            del conn

    @contextmanager
    def connection(self):
        conn = self.get_connection()
        try:
            yield conn
        finally:
            self.release_connection(conn)


class MinioManager:
    def __init__(self):
        self.pool = MinioConnectionPool()
        self.temp_file_path = os.path.join(Path(__file__).parents[1], 'temp')

    def set_public_read_policy(self, bucket_name=None):
        with self.pool.connection() as conn:
            if bucket_name:
                resource = [f"arn:aws:s3:::{bucket_name}/*"]
            else:
                resource = ["arn:aws:s3:::*/*"]

            policy = {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {"AWS": "*"},
                        "Action": ["s3:GetObject"],
                        "Resource": resource
                    }
                ]
            }

            if bucket_name:
                conn.set_bucket_policy(bucket_name, json.dumps(policy))
            else:
                buckets = conn.list_buckets()
                for bucket in buckets:
                    conn.set_bucket_policy(bucket.name, json.dumps(policy))

    def list_buckets(self):
        with self.pool.connection() as conn:
            return conn.list_buckets()

    def bucket_exists(self, bucket_name: str) -> bool:
        with self.pool.connection() as conn:
            if not conn.bucket_exists(bucket_name):
                    conn.make_bucket(bucket_name)

    def put(self, bucket, fnm, binary,size):
        for attempt in range(3):
            with self.pool.connection() as conn:
                try:
                    if not conn.bucket_exists(bucket):
                        conn.make_bucket(bucket)
                        self.set_public_read_policy(bucket)
                    return conn.put_object(bucket, fnm, binary, size)
                except Exception as e:
                    print(f"尝试{attempt + 1}次上传{bucket}/{fnm}失败: " + str(e))
                    time.sleep(min(5, 1 + attempt))
        raise Exception(f"上传文件失败，尝试3次后仍失败: {bucket}/{fnm}")

    def rm(self, bucket, fnm):
        with self.pool.connection() as conn:
            try:
                conn.remove_object(bucket, fnm)
            except Exception as e:
                print(f"移除{bucket}/{fnm}失败: " + str(e))

    def get(self, bucket, fnm):
        for attempt in range(3):
            with self.pool.connection() as conn:
                try:
                    r = conn.get_object(bucket, fnm)
                    return r.read()
                except Exception as e:
                    print(f"尝试{attempt + 1}次获取{bucket}/{fnm}失败: " + str(e))
                    time.sleep(min(5, 1 + attempt))
        raise Exception(f"获取文件失败，尝试3次后仍失败: {bucket}/{fnm}")


    def obj_exist(self, bucket, fnm):
        with self.pool.connection() as conn:
            try:
                conn.stat_object(bucket, fnm)
                return True
            except Exception:
                return False

    def get_objects(self,bucket,fnm):
        with self.pool.connection() as conn:
            try:
                if conn.bucket_exists(bucket):
                    objects = conn.list_objects(bucket, prefix=fnm, recursive=True)
                    return objects
            except Exception as e:
                print(f"获取{bucket}/{fnm}失败: " + str(e))

    def download_file(self,bucket,object_name):
        with tempfile.NamedTemporaryFile(suffix='.mp4',dir=self.temp_file_path,delete=True) as temp_file:
            with self.pool.connection() as conn:
                conn.fget_object(bucket,object_name,temp_file.name)
                return temp_file.name


    def upload_file(self,bucket,object_name,fname):
        with self.pool.connection() as conn:
            conn.fput_object(bucket, object_name, fname)
            return True


    def get_public_url(self, bucket, fnm):
        file_url = quote(f"/{bucket}/{fnm}")
        _url = f"{self.pool.public_url_prefix}{file_url}"
        return _url


    def get_presigned_url(self, bucket, fnm, expires):
        for attempt in range(3):
            with self.pool.connection() as conn:
                try:
                    return conn.get_presigned_url("GET", bucket, fnm, expires)
                except Exception as e:
                    print(f"尝试{attempt + 1}次获取{bucket}/{fnm}的预签名URL失败: " + str(e))
                    time.sleep(min(5, 1 + attempt))
        raise Exception(f"获取预签名URL失败，尝试3次后仍失败: {bucket}/{fnm}")


MINIO = MinioManager()

