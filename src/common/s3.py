import os
import sys
import time
import boto3
from botocore.client import Config
from botocore.exceptions import ClientError
from io import BytesIO

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))

from .config import g_config
from .log import logger
from .utils import singleton

s3_conf = g_config.get("s3", {})

@singleton
class S3Conn(object):
    def __init__(self):
        self.conn = None
        self.__open__()

    def __open__(self):
        try:
            if self.conn:
                self.__close__()
        except Exception as e:
            pass

        try:
            # 使用 boto3 连接 MinIO
            self.conn = boto3.client(
                's3',
                endpoint_url=f"http://{s3_conf['host']}", # 注意：boto3 需要完整的 URL
                aws_access_key_id=s3_conf["user"],
                aws_secret_access_key=s3_conf["password"],
                config=Config(signature_version='s3v4'),
                region_name='us-east-1' # MinIO 默认区域
            )
        except Exception as e:
            logger.error(
                "Fail to connect %s " % s3_conf["host"] + str(e))
            raise Exception("Failed to connect s3")

    def __close__(self):
        # boto3 client 是无状态的，通常不需要显式关闭，但为了保持接口一致
        del self.conn
        self.conn = None

    def health(self):
        bucket, fnm, binary = "txtxtxtxt1", "txtxtxtxt1", b"_t@@@1"
        try:
            # 检查 bucket 是否存在
            try:
                self.conn.head_bucket(Bucket=bucket)
            except ClientError:
                self.conn.create_bucket(Bucket=bucket)
            
            r = self.conn.put_object(
                Bucket=bucket, 
                Key=fnm, 
                Body=binary
            )
            return r
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return None

    def put(self, bucket, fnm, binary):
        for _ in range(3):
            try:
                # 检查并创建 bucket
                try:
                    self.conn.head_bucket(Bucket=bucket)
                except ClientError:
                    self.conn.create_bucket(Bucket=bucket)

                r = self.conn.put_object(
                    Bucket=bucket, 
                    Key=fnm, 
                    Body=binary
                )
                return r
            except Exception as e:
                logger.error(f"Fail put {bucket}/{fnm}: " + str(e))
                self.__open__()
                time.sleep(1)

    def rm(self, bucket, fnm):
        try:
            self.conn.delete_object(Bucket=bucket, Key=fnm)
        except Exception as e:
            logger.error(f"Fail rm {bucket}/{fnm}: " + str(e))

    def get(self, bucket, fnm):
        for _ in range(1):
            try:
                response = self.conn.get_object(Bucket=bucket, Key=fnm)
                return response['Body'].read()
            except Exception as e:
                logger.error(f"fail get {bucket}/{fnm}: " + str(e))
                self.__open__()
                time.sleep(1)
        return

    def obj_exist(self, bucket, fnm):
        try:
            self.conn.head_object(Bucket=bucket, Key=fnm)
            return True
        except ClientError:
            return False
        except Exception as e:
            logger.error(f"obj exist {bucket}/{fnm}: " + str(e))
        return False

    def get_presigned_url(self, bucket, fnm, expires):
        for _ in range(10):
            try:
                return self.conn.generate_presigned_url(
                    'get_object',
                    Params={'Bucket': bucket, 'Key': fnm},
                    ExpiresIn=expires
                )
            except Exception as e:
                logger.error(f"fail get {bucket}/{fnm}: " + str(e))
                self.__open__()
                time.sleep(1)
        return

if __name__ == "__main__":
    conn = S3Conn()
    if len(sys.argv) > 2:
        opt = sys.argv[1]
        fnm = sys.argv[2]
        if opt == "get":
            with open(fnm, "wb") as fout:
                bts = conn.get("test", fnm)
                if bts:
                    fout.write(bts)
        elif opt == "put":
            items = fnm.split("/")
            db_fnm = items[-1]
            print(f"filename in db: {db_fnm}")
            with open(fnm, "rb") as fin:
                binary = fin.read()
                print(f"binary length = {len(binary)}")
                print(conn.put("test", db_fnm, binary))
