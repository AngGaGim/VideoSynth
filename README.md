<div align="center">

# VideoSynth 🎞️
___


输入一段视频文案，即可自动匹配视频素材、生成字幕、合成音频，输出一段短视频。

[![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)

</div>


## 功能特性 🎯

### 采集视频
- [x] 支持 AI 生成多个搜索关键词
- [x] 兼容统一网关、聚合平台调用 AI 模型
- [x] 支持从 [Pexels 平台](https://www.pexels.com/api/) 搜索和下载视频素材。下载前需配置 API Key

### 处理素材
- [x] 支持对已下载的视频素材进行自定义时长的切片
- [x] 支持随机、顺序两种切片模式
- [x] 支持调用 CogVLM视频理解模型对素材生成中英文本描述，并写向量库

### 配音、字幕与配乐
- [x] 支持通过 TTS 生成中英文配音。选择英文时，先将中文文案翻译成英文
- [x] 支持根据配音的逐词时间戳生成 SRT 字幕，并将字幕压入视频画面
- [x] 支持调整素材播放速度，使画面时长与配音匹配
- [ ] 支持在成片中混入背景音乐

## 视频生成流程

```mermaid
flowchart TD
    subgraph library[素材入库]
        clips[采集视频并切片] --> describe[CogVLM 描述片段，再翻译成中文]
        clips --> assets[(MinIO 视频素材)]
        describe --> index[(Elasticsearch 素材索引：中文描述向量和素材路径)]
    end

    request[提交文案和语言] --> split[按中文句号拆分并创建任务]
    split --> vector[按文案顺序将当前分句原文转为向量]

    subgraph matching[逐句匹配素材]
        exclude[排除本任务前面分句已选中的素材 ID]
        rank[按余弦相似度降序排列，取第 1 名]
        save[记录分句编号和素材路径，将素材 ID 加入排除列表]
        exclude --> rank --> save
    end

    vector --> exclude
    index --> exclude
    save -. 还有分句时继续匹配 .-> vector
    save --> download[下载匹配片段]
    assets --> download
    save --> tts[生成旁白和字幕，英文模式先翻译]
    download --> compose[按旁白时长调整画面，替换原声并烧录字幕]
    tts --> compose
    compose --> merge[全部片段完成后拼接为 MP4]
    merge --> publish[上传到 MinIO，回写成片 URL]
```

素材匹配使用分句原文和素材中文描述的向量，得分为「余弦相似度 + 1.0」。每句从剩余候选中选最高分的素材，当前未设置最低相似度阈值。
