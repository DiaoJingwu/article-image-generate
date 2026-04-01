# APIMart API 参考文档

## 概述

APIMart 提供与 OpenAI 兼容的 API 接口，可用于调用各种 AI 模型，包括图像生成模型。

## API 端点

```
POST https://api.apimart.ai/v1/chat/completions
```

## 认证

在请求头中添加 Authorization 字段：

```
Authorization: Bearer YOUR_API_KEY
```

## 图像生成模型

- **模型名称**: `gemini-3-pro-image-preview` (别名: Nano Banana Pro / Nano Banana 2)

## 请求格式

```json
{
  "model": "gemini-3-pro-image-preview",
  "messages": [
    {
      "role": "user",
      "content": "你的图像生成 prompt"
    }
  ],
  "max_tokens": 2000
}
```

## 响应格式

### 异步模式（返回 task_id）

```json
{
  "task_id": "xxx",
  "status": "processing"
}
```

轮询任务状态（**注意：需要添加 language 参数**）：
```
GET https://api.apimart.ai/v1/tasks/{task_id}?language=zh
```

任务完成后的响应（**新格式**）：
```json
{
  "status": "completed",
  "result": {
    "images": [
      {
        "url": ["https://..."]
      }
    ]
  }
}
```

获取图片 URL：`result["result"]["images"][0]["url"][0]`

### 直接返回模式

```json
{
  "choices": [
    {
      "message": {
        "content": "https://..."
      }
    }
  ]
}
```

## 图像风格指导

### 手绘漫画风格 prompt 示例

```
手绘漫画风格，温暖、亲和、有故事感。
横向16:9构图，画面干净，主体清晰。
如有文字使用中文。
避免：写实风格、赛博朋克、过度复杂的背景。
```

### 常见参数说明

| 参数 | 说明 | 推荐值 |
|------|------|--------|
| max_tokens | 最大生成长度 | 2000 |
| temperature | 创造性程度 | 0.7 |

## 注意事项

1. 生成的图像链接有效期为 24 小时
2. API 调用为异步模式，可能需要轮询任务状态
3. 每次调用可能需要 30-60 秒完成
4. 建议设置合理的超时时间

## 错误处理

常见错误码：

| 状态码 | 说明 |
|--------|------|
| 400 | 请求参数错误 |
| 401 | API Key 无效 |
| 429 | 请求频率过高 |
| 500 | 服务器内部错误 |