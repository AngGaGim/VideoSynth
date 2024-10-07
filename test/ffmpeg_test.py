

### 示例代码
import ffmpeg
import io
from minio import Minio
from minio.error import S3Error
import time
from moviepy.editor import VideoFileClip


# MinIO 配置
minio_client = Minio(
    "localhost:9005",  # 替换为 MinIO 服务器的地址
    access_key="video",  # 使用 MinIO 配置中的访问密钥
    secret_key="video12345",  # 使用 MinIO 配置中的秘密密钥
    secure=False  # 根据是否使用 HTTPS 选择 True 或 False
)

bucket_name = "video"
video_file_path = r"D:\pycharm_project\vid-synth\data\clipped\10s\2406463-hd_1280_720_24fps_1.mp4"
objects = minio_client.list_objects('video','data/unclipped',recursive=True)

file=[ obj.object_name for obj in objects][0]
print(file)
import tempfile
# 下载视频文件到临时文件

with tempfile.NamedTemporaryFile(delete=True) as temp_file:
    minio_client.fget_object(bucket_name, file, temp_file.name)

    start_time = time.perf_counter()
    #
    clip=VideoFileClip(temp_file.name)
    processed_clip=clip.subclip(0,5)
    # 创建一个临时文件
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as temp_file:
        temp_file_path = temp_file.name
        # 写入处理后的视频到临时文件
        print(temp_file_path)
        processed_clip.write_videofile(temp_file_path, codec='libx264', fps=24)
    minio_client.fput_object('video','test.mp4',temp_file_path)

    #

    # # 获取视频时长
    # probe = ffmpeg.probe(temp_file.name)
    # print(probe)

    # video_duration = float(probe['format']['duration'])
    # print(f"视频时长: {video_duration} 秒")
    #
    # # 创建一个内存中的字节流
    # video_buffer = io.BytesIO()
    #
    # # 使用 ffmpeg 将视频的第1秒到第10秒写入字节流
    # with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as temp_file1:
    #     temp_file_path = temp_file1.name
    # process = (
    #     ffmpeg
    #     .input(temp_file.name, ss=1, t=5)  # 从第1秒开始，持续9秒
    #     .output(temp_file_path, format='mp4', vcodec='libx264', acodec='aac')
    #     .run()
    # )
    # minio_client.fput_object('video','test.mp4',temp_file_path)



    # # 读取 ffmpeg 的输出到字节流
    # stdout, stderr = process.communicate()
    # video_buffer.write(stderr)
    #
    # # 重置指针到流的开头
    # video_buffer.seek(0)
    # print(video_buffer.getbuffer().nbytes)
    # # 上传到 MinIO
    # try:
    #     minio_client.put_object(
    #         bucket_name,
    #         "your_video.mp4",  # 上传后在 MinIO 中的文件名
    #         video_buffer,
    #         video_buffer.getbuffer().nbytes,  # 文件大小
    #         content_type='video/mp4'  # 设置内容类型
    #     )
    #     print("视频上传成功！")
    # except S3Error as e:
    #     print("上传失败:", e)
    #


    end_time=time.perf_counter()
    print(end_time-start_time)