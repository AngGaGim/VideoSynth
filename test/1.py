# -*- coding:utf-8 -*-
# @project: video_clip
# @filename: 1.py
# @author: hongjiayin
# @time:  2024/08/24 12:14

class MyClass:
    def __init__(self, value):
        self.value = value

    @classmethod
    def create_instance(cls, value):
        instance = cls(value)# 实例化类本身
        print(instance.value)
        return instance
#
# obj = MyClass.create_instance(10)
from moviepy.video.io.VideoFileClip import VideoFileClip
path="D:/pycharm_project/video_clip/data/unclipped/depot/19896989-hd_1280_720_25fps.mp4."
video=VideoFileClip(path)
import random
duration=10
start_time = random.uniform(0, video.duration - duration)
print(start_time)
print(video.duration)
print(int(start_time))
print(start_time + duration)
segment = video.subclip(int(start_time), start_time + duration)
