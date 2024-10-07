from minio import Minio
from minio.error import S3Error

# 初始化 MinIO 客户端
client = Minio(
    "localhost:9005",  # 替换为 MinIO 服务器的地址
    access_key="video",  # 使用 MinIO 配置中的访问密钥
    secret_key="video12345",  # 使用 MinIO 配置中的秘密密钥
    secure=False  # 根据是否使用 HTTPS 选择 True 或 False
)

# 目标桶名和文件名
bucket_name = "video"
file_path = r"D:\pycharm_project\vid-synth\data\clipped\10s\2406463-hd_1280_720_24fps_1.mp4"
object_name = "data/clipped/video.mp4"

# 确保桶存在
try:
    if not client.bucket_exists(bucket_name):
        client.make_bucket(bucket_name)
except S3Error as e:
    print(f"Error: {e}")

# 上传文件
# try:
#     client.put_object()
#     # client.fput_object(bucket_name, object_name, file_path)
#     print(f"'{file_path}' has been uploaded to '{bucket_name}' as '{object_name}'.")
# except S3Error as e:
#     print(f"Error: {e}")
#

# 读取文件夹
from moviepy.editor import VideoFileClip
bucket_name = "video"
fnm = "data/unclipped/"


# 下载文件
import tempfile
# objects = client.list_objects(bucket_name, prefix=fnm, recursive=True)
# for obj in objects:
#     with tempfile.NamedTemporaryFile(delete=True) as temp_file:
#         object_name= obj.object_name
#         client.fget_object(bucket_name,object_name,temp_file.name)
#         clip = VideoFileClip(temp_file.name)
#         print(f"视频时长: {clip.duration}秒")

import io
# 上传视频
video_file_path=r"D:\pycharm_project\vid-synth\data\clipped\10s\2406463-hd_1280_720_24fps_1.mp4"
with VideoFileClip(video_file_path) as video:
    # 创建一个内存中的字节流
    video_buffer = io.BytesIO()
    # 使用 ffmpeg 将视频写入字节流
    segment = video.subclip(1, 10)

    segment.write_videofile(video_buffer, codec='libx264', audio_codec='aac', temp_audiofile='temp-audio.m4a',
                          remove_temp=True)

    # 重置指针到流的开头
    video_buffer.seek(0)
    try:
        client.put_object(
            bucket_name,
            "your_video.mp4",  # 上传后在 MinIO 中的文件名
            video_buffer,
            video_buffer.getbuffer().nbytes,  # 文件大小
            content_type='video/mp4'  # 设置内容类型
        )
        print("视频上传成功！")
    except S3Error as e:
        print("上传失败:", e)
