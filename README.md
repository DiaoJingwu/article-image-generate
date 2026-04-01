# Article Image Generate

为文章生成手绘漫画风格配图的 Claude Code Skill。

## 功能

- 自动分析文章内容，生成2-5张配图方案
- 支持开头、中间、结尾等位置的配图
- 手绘漫画风格：温暖、亲和、有故事感
- 横向16:9构图，支持中文文字显示

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/你的用户名/article-image-generate.git
cd article-image-generate
```

### 2. 配置 API Key

```bash
cp scripts/config.py.template scripts/config.py
```

编辑 `scripts/config.py`，填入你的 APIMart API Key：

```python
API_KEY = "你的API密钥"
```

> API Key 申请地址：https://apimart.ai

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 运行

```bash
python scripts/generate_images.py "文章内容..."
```

或从文件读取：

```bash
python scripts/generate_images.py -f article.txt
```

## 依赖

- Python 3.7+
- requests

```bash
pip install requests
```

## 项目结构

```
article-image-generate/
├── SKILL.md                 # Skill 说明文档
├── README.md                # 项目说明
├── .gitignore               # Git 忽略配置
├── scripts/
│   ├── config.py.template   # 配置模板
│   ├── generate_images.py   # 图像生成脚本
│   └── config.py            # 配置文件 (需手动创建)
└── references/
    └── api_reference.md     # API 参考文档
```

## 注意事项

- 生成的图像链接有效期为 24 小时
- API 调用为异步模式，每次可能需要 30-60 秒
- 生成的图片保存在当前工作目录

## 许可证

MIT License