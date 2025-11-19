# Key Agent - AI驱动的敏感信息检测系统
## 项目概述

Key Agent 是一个高性能的自动化密钥检测工具,利用大语言模型(LLM)的语义理解能力,从大量文件中智能识别和提取各类敏感信息,包括API密钥、私钥、密码哈希、区块链地址、数据库凭证等30余种密钥类型。

该项目采用**批量并发处理架构**,可以通过将多个小文件合并为一个批次发送给AI模型,显著降低API调用成本,同时保持高准确率和召回率。

## 核心特性

### 1. **批量智能检测**
- 每批次处理1-60个文件(可自定义配置数量)
- 单次AI调用分析多个文件,大幅降低token消耗
- 自动关联检测结果与源文件

### 2. **高并发处理能力**
- 支持100个批次并发执行(可自行调整)
- 基于asyncio异步架构,充分利用I/O等待时间
- Semaphore信号量控制并发数,避免API限流

### 3. **全面的密钥类型覆盖**
支持检测30+种密钥格式,包括:
- **云服务密钥**: OpenAI/AWS/Google/Tencent Cloud API Keys
- **开发平台令牌**: GitHub/Slack/Stripe/SendGrid Tokens
- **加密私钥**: RSA/EC/DSA Private Keys, PEM证书
- **密码哈希**: MD5/SHA1/SHA256/bcrypt等
- **区块链资产**: Bitcoin/Ethereum地址和私钥, 助记词
- **数据库凭证**: MySQL/MongoDB/PostgreSQL/Redis连接串
- **JWT令牌**: 标准和空签名JWT
- **产品序列号**: Microsoft/Syncthing设备ID等

### 4. **智能容错机制**
- 429限流错误自动重试(指数退避策略)
- JSON解析容错(支持修复常见格式错误)
- 超大批次自动跳过,避免阻塞
- 详细的错误分类和日志记录

### 5. **实时进度监控**
- 终端实时显示处理进度
- 每批次显示运行时间(Runtime)
- 统计发现的密钥数量
- 处理状态分类(成功/空结果/错误/解析失败)

## 技术架构

### 技术栈
- **语言**: Python 3.x
- **依赖管理**: UV (现代Python包管理器)
- **AI框架**: pydantic-ai
- **模型提供商**: OpenAI兼容接口(支持DeepSeek/GLM-4/GPT-5等)
- **异步框架**: asyncio

### 文件结构
```
d:/key_agent/
├── agent.py          # 主程序入口,实现批量并发处理逻辑
├── tools.py          # 工具函数库(文件读写/批量读取)
├── pyproject.toml    # 项目配置和依赖声明
├── datafile/         # 待检测的数据文件目录
├── answer.json       # 检测结果输出(JSON格式)
└── process_log_*.txt # 运行日志(带时间戳)
```

### 核心模块说明

#### **agent.py - 主控制器**
- `create_fresh_agent()`: 为每个批次创建独立AI Agent实例,避免上下文污染
- `process_single_batch()`: 异步处理单个文件批次,包含重试逻辑
- `process_files_concurrent()`: 并发调度器,管理所有批次的并行执行
- `main()`: 命令行交互入口

#### **tools.py - 工具库**
- `read_datafile()`: 读取datafile目录下单个文件(支持行范围)
- `read_batch_files()`: **核心函数**,批量读取并组织多个文件为结构化格式
- `write_file()`: 安全写入根目录文件(含路径验证)
- `read_json_file()`: 读取JSON配置文件
- `list_datafiles()`: 列出datafile目录所有文件

## 工作原理

### 检测流程
```
1. 扫描datafile目录获取文件列表
2. 按batch_size(默认1个)分组
3. 每批次创建独立Agent实例
4. 调用read_batch_files读取文件内容
5. 发送结构化数据给AI模型分析
6. 解析JSON格式的检测结果
7. 线程安全地追加到answer.json
8. 记录处理状态和运行时间
9. 重复直到所有批次完成
```

### 批量文件格式
工具函数`read_batch_files`将多个文件组织为:
```
==========FILE_START: file1.txt==========
文件1的内容...
==========FILE_END: file1.txt==========

==========FILE_START: file2.txt==========
文件2的内容...
==========FILE_END: file2.txt==========
```

AI模型通过文件标记识别每个文件边界,确保检测结果正确关联源文件。

### AI提示词设计
系统提示词包含:
- 30+种密钥的正则表达式模式
- 字符串拼接/内联使用等3个典型案例
- 熵值检测策略(Shannon entropy > 3.0)
- 严格的JSON输出格式要求
- 文件关联规则(file_hash字段)

## 使用方法

### 环境准备
```bash
# 1. 安装UV包管理器(如未安装)
pip install uv

# 2. 进入项目目录
cd /path/to/key_agent

# 3. 安装依赖
uv sync
```

### 配置API密钥
在项目根目录创建`.env`文件:
```env
OPEN_API_KEY=your_openai_api_key_here
# 或使用其他兼容接口
# OPENAI_API_KEY=your_deepseek_key
# siliconflow_api_key=your_siliconflow_key
```

### 运行检测
```bash
# 方式: 命令行运行
uv run python agent.py

# 输入start开始处理
Input: start
```

### 调整性能参数
修改`agent.py`中的配置:
```python
# 并发批次数(默认100)
asyncio.run(process_files_concurrent(concurrency=100, batch_size=1))

# batch_size: 每批文件数
# - 小文件(1KB): 建议50-100
# - 中型文件(2-5KB): 建议15-30
# - 大文件(10KB+): 建议5-10
```

## 输出结果

### answer.json 格式
```json
[
  {
    "file_hash": "example1.txt",
    "value": "sk-proj-aBcD1234EfGh5678IjKlMnOpQrStUvWx"
  },
  {
    "file_hash": "example2.py",
    "value": "-----BEGIN RSA PRIVATE KEY-----\nMIIE..."
  }
]
```

### 日志示例
```
🔍 Starting batch processing (concurrency=200, batch_size=10)...
📊 Total: 5000 files, divided into 500 batches

[Batch 1/500] file001.txt... (10 files) ✅ Found 3 secret(s) | Runtime: 2s
[Batch 2/500] file011.txt... (10 files) ℹ️  No secrets | Runtime: 4s
[Batch 3/500] file021.txt... (10 files) ⚠️  Parse error: Unexpected token | Runtime: 6s

✨ Complete in 245s (4.1min)! Total secrets: 1234
📄 Results saved to: answer.json
📋 Log saved to: process_log_20251114_153045.txt
```

## 性能优化建议

### 1. **批次大小优化**
- 根据文件平均大小动态调整batch_size
- 避免单批次超过模型上下文限制(131K tokens)
- 小文件可增大批次,大文件需减小批次

### 2. **并发数调整**
- API限流严格时降低concurrency
- 高性能API可提升至500+并发
- 监控429错误频率动态调优

### 3. **模型选择**
- 成本敏感: DeepSeek-Chat (¥1/百万tokens)
- 准确率优先: GPT-4o/GPT-5
- 平衡方案: GLM-4.6, Qwen系列

### 4. **重试策略**
- 当前配置: 3次重试,指数退避(2s/4s/8s)
- 可根据API稳定性调整`max_retries`参数

## 注意事项

1. **运行命令**: 必须使用`uv run python agent.py`,直接运行会因缺少依赖报错
2. **文件编码**: 自动处理UTF-8编码,非UTF-8文件使用`errors='ignore'`跳过无效字符
3. **路径安全**: 所有文件写入包含路径遍历检查,防止目录穿越攻击
4. **并发安全**: answer.json写入使用asyncio.Lock保证线程安全
5. **日志持久化**: 终端输出同步写入时间戳日志文件,便于审计和调试

## 典型应用场景

- **代码安全审计**: 扫描Git仓库中意外提交的密钥
- **泄露事件响应**: 快速检测数据泄露中的敏感信息
- **合规性检查**: DevSecOps流程中的自动化密钥检测
- **安全培训**: 生成密钥检测测试数据集
- **竞赛/CTF**: 自动化提取隐藏在文件中的flag

## 扩展开发

### 添加新工具函数
在`tools.py`中定义,然后在`agent.py`中注册:
```python
agent = Agent(
    model,
    system_prompt=SYSTEM_PROMPT,
    tools=[tools.read_batch_files, tools.your_new_tool]
)
```

### 切换AI模型
修改`agent.py`中的model配置:
```python
model = OpenAIModel(
    "your-model-name",
    provider=OpenAIProvider(
        api_key=os.getenv('YOUR_API_KEY'),
        base_url="https://your-api-endpoint.com/v1"
    )
)
```

### 自定义检测规则
编辑`SYSTEM_PROMPT`变量,添加新的正则表达式模式或检测逻辑。

## 项目优势

- **成本效率**: 批量处理比逐文件处理节省80%+ API费用
- **高准确率**: 利用LLM语义理解,减少正则匹配的误报
- **易于扩展**: 模块化设计,添加新规则无需修改核心逻辑
- **生产就绪**: 完善的错误处理、日志记录和并发控制
- **跨平台**: 纯Python实现,Windows/Linux/macOS通用

---

**项目维护**: 持续优化提示词和检测规则,保持与最新密钥格式的兼容性
**许可**: 请遵循项目使用协议,谨慎处理检测到的敏感信息
