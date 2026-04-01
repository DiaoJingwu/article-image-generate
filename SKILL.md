---
name: article-image-generate
description: 为文章生成配图。使用 APIMart API 为用户的文章生成3张手绘漫画风格的配图（开头、中间、结尾各一张），支持中文文字显示，适用于文章配图、内容可视化等场景。触发条件：用户要求为文章生成配图、为内容生成插图、生成漫画风格图像等。
---

# Article Image Generate

为文章生成手绘漫画风格配图。

## 工作流程

1. **接收文章**：用户输入文章内容
2. **分析文章**：使用你的理解能力分析文章的主题、结构、情感
3. **生成配图方案**：提出配图建议（位置如开头/中间/结尾、每张图的内容描述）
4. **展示方案**：以清晰格式展示给用户，包含：
   - 配图数量建议（2-5张，基于文章长度）
   - 每张图的位置和内容建议
   - 保存路径
5. **等待用户确认**：用户确认后继续
6. **调用脚本**：执行 `python scripts/generate_images.py` 生成图像
7. **返回结果**：返回图片本地路径

## 图像风格

- **风格**: 手绘漫画风格，温暖、亲和、有故事感
- **禁忌**: 不偏写实、不偏赛博朋克
- **构图**: 横向 16:9 构图，画面干净，主体清晰
- **文字**: 图片中如有文字，使用中文

## 脚本使用

运行 `scripts/generate_images.py` 生成图像：

```bash
python scripts/generate_images.py "文章内容..."
```

或在 Python 代码中调用：

```python
from scripts.generate_images import generate_images

images = generate_images("文章内容...")
# 返回结果包含本地保存的图片路径
```

### 输出目录

图片默认保存在当前工作目录。可通过以下方式自定义：

1. 运行脚本前 `cd` 到目标目录
2. 或修改 `scripts/generate_images.py` 中的 `get_output_dir()` 函数

### 文件命名

生成的文件名格式为：`{位置}_{uuid}.png`
- 开头: `开头_a1b2c3d4.png`
- 中间: `中间_e5f6g7h8.png`
- 结尾: `结尾_i9j0k1l2.png`

## 配置

1. 复制 `scripts/config.py.template` 为 `scripts/config.py`
2. 在 `scripts/config.py` 中填入你的 APIMart API Key：
   - 申请地址：https://apimart.ai

```python
API_KEY = "你的API密钥"
```

## 输出格式

### 配图方案展示（供用户确认）

```json
{
  "image_plan": {
    "total": 3,
    "output_dir": "D:/path/to/文章标题/",
    "details": [
      {"index": 1, "position": "开头", "content": "场景描述...", "suggestion": "文章第1-2段后"},
      {"index": 2, "position": "中间", "content": "场景描述...", "suggestion": "文章中间位置"},
      {"index": 3, "position": "结尾", "content": "场景描述...", "suggestion": "文章结尾"}
    ]
  }
}
```

### 用户确认后的生成结果

```json
{
  "image_plan": {...},
  "images": [
    {"index": 1, "position": "开头", "path": "D:/.../1_开头.png", "url": "...", "status": "success"},
    {"index": 2, "position": "中间", "path": "D:/.../2_中间.png", "url": "...", "status": "success"},
    {"index": 3, "position": "结尾", "path": "D:/.../3_结尾.png", "url": "...", "status": "success"}
  ]
}
```

## 注意事项

- **用户确认后才执行生成**：配图方案展示后，需要用户明确确认才会调用 API
- **动态配图数量**：根据文章长度和结构复杂度，智能决定2-5张配图
- 生成的图像链接有效期为 24 小时
- API 调用为异步模式，需要轮询任务状态
- 每次调用可能需要 30-60 秒完成

## 详细参考

- API 详细文档：See [references/api_reference.md](references/api_reference.md)