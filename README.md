# RAG 基础服务项目
@Maintainer: [huangbaichao](bc.h@foxmail.com)

## 项目简介
RAG基础服务项目是一个基于Flask的服务项目，主要提供了一些基础的服务，如：应用模版、工具服务等。

## 项目依赖环境
- Python 3
- Docker

## 项目结构
```
.
├── constants 常量
├── controllers 控制器，主要用于处理请求
│   ├── console 控制台类请求，暂时只包含API-keys的管理
│   └── service_api 服务类请求
│       ├── templates 应用模版相关
│       └── tools 工具类相关
├── core 核心代码
│   ├── errors
│   │   └── tools
│   ├── provider
│   └── tools
│       └── utils
├── dev 代码格式化工具
├── docker 部署相关，本地开发环境使用docker-compose.local.yml
│   ├── nginx
│   └── volumes
├── extensions 扩展
├── fields 字段声明，声明api回参字段
│   └── tools
├── libs
├── migrations 数据库迁移日志
├── models 数据库模型
│   └── tools
├── schedule 定时任务
├── services 服务，主要用于处理业务逻辑及数据库操作
│   ├── templates
│   └── tools
├── tasks 异步任务
│   └── tools
└── test 测试用例
```

## 项目启动
1. 使用docker-compose安装依赖
2. 拷贝.env.example为.env
3. 修改.env中的配置
4. 启动api服务
    ```
    flask run --debug
    ```
5. 启动定时任务（可选）
    ```
    export MODE=beat && sh docker/entrypoint.sh
    ```
6. 启动异步任务（可选）
    ```
    export MODE=worker && sh docker/entrypoint.sh
    ```

## 数据库同步
```
flask db upgrade
```

## 数据库新增表
1. 在models中新增表或者修改表结构
2. 执行数据库同步命令生成迁移文件（写清楚迁移文件的作用）
    ```
    flask db migrate -m "add comment"
    ```
3. 执行数据库同步命令同步数据库
    ```
    flask db upgrade
    ```
4. 提交到git，写清楚git提交的内容
5. 通知相关人员

## git开发、提交规范
1. 每个功能点或者bug修复都要在git上新建一个分支，分支名字格式为：feature/xxx、fix/xxx
2. 数据库迁移文件提交尽量单独提交，不要和业务代码混在一起
3. 每次提交都要写清楚提交的内容
4. 提交规范：type: # [content]，例如：fix: # 修复了xxx问题
5. 提交类型：fix、feature、docs、style、refactor、test、chore等
