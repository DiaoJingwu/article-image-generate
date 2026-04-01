#!/usr/bin/env python3
"""
Article Image Generator

为文章生成配图的脚本，使用模型分析文章结构确定配图方案，
使用 APIMart API 生成手绘漫画风格的图像。

工作流程：
1. 分析文章结构和表达逻辑
2. 生成配图方案（动态2-5张）
3. 展示方案供用户确认
4. 用户确认后生成图像
"""

import os
import sys
import json
import time
import requests
import uuid
from typing import List, Dict, Optional

# API 配置
API_ENDPOINT = "https://api.apimart.ai/v1/images/generations"
API_MODEL = "gemini-3-pro-image-preview"
TASK_STATUS_URL = "https://api.apimart.ai/v1/tasks"

# 尝试从 config.py 导入 API Key
try:
    import config
    API_KEY = config.API_KEY
except (ImportError, AttributeError):
    API_KEY = None

# 图像风格 prompt
STYLE_PROMPT = """手绘漫画风格，温暖、亲和、有故事感，不偏写实、不偏赛博朋克。
横向16:9构图，画面干净，主体清晰，如有文字使用中文。"""


def get_api_key() -> str:
    """获取 API Key"""
    global API_KEY
    if not API_KEY:
        try:
            import config
            API_KEY = config.API_KEY
        except (ImportError, AttributeError):
            raise ValueError("请在 scripts/config.py 中设置 API_KEY")
    return API_KEY


def get_output_dir(article_title: str = "output") -> str:
    """获取当前工作目录，直接保存图片"""
    # 不创建子文件夹，直接使用当前工作目录
    output_dir = os.getcwd()
    return output_dir


def extract_article_title(article: str) -> str:
    """从文章内容中提取标题（取第一行或前30个字符）"""
    lines = article.strip().split('\n')
    first_line = lines[0] if lines else ""

    # 如果第一行是标题（较短且没有标点），直接使用
    if first_line and len(first_line) <= 50:
        # 清理标题中的非法文件名字符
        title = first_line.replace('/', '_').replace('\\', '_').replace(':', '_')
        title = title.replace('"', '_').replace('*', '_').replace('?', '_').replace('|', '_')
        return title[:30]

    # 否则使用默认标题
    return "article_images"


def download_image(image_url: str, save_path: str) -> bool:
    """下载图片并保存到本地"""
    try:
        response = requests.get(image_url, timeout=60)
        if response.status_code == 200:
            with open(save_path, 'wb') as f:
                f.write(response.content)
            print(f"图片已保存到: {save_path}", file=sys.stderr)
            return True
        else:
            print(f"下载图片失败，状态码: {response.status_code}", file=sys.stderr)
            return False
    except Exception as e:
        print(f"下载图片出错: {e}", file=sys.stderr)
        return False


def split_article(article: str) -> List[str]:
    """将文章分成三段：前30%、中间30%、最后30%"""
    total_length = len(article)
    if total_length == 0:
        return ["", "", ""]

    # 计算分割点
    start_end = int(total_length * 0.3)
    middle_end = int(total_length * 0.6)

    first_part = article[:start_end].strip()
    middle_part = article[start_end:middle_end].strip()
    last_part = article[middle_end:].strip()

    # 如果某段太短，尝试从上下文获取更多内容
    if len(first_part) < 50 and total_length > 100:
        first_part = article[:min(start_end + 100, middle_end)].strip()
    if len(middle_part) < 50 and total_length > 100:
        middle_part = article[start_end:middle_end + 100].strip() if middle_end < total_length else middle_part
    if len(last_part) < 50 and total_length > 100:
        last_part = article[middle_end:].strip()

    return [first_part, middle_part, last_part]


def build_prompt(article_segment: str, position: str) -> str:
    """为文章段落构建图像生成 prompt"""
    return f"""为以下文章内容生成配图：

文章内容：{article_segment}

图像要求：{STYLE_PROMPT}

请生成一张与文章内容相关的插图，画面要有故事感，能够表达文章的主题和情感。"""


def submit_image_task(api_key: str, prompt: str) -> Optional[str]:
    """提交图像生成任务，返回 task_id"""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": API_MODEL,
        "prompt": prompt,
        "size": "16:9",  # 横向16:9构图
        "n": 1,
        "resolution": "1K"
    }

    try:
        response = requests.post(
            API_ENDPOINT,
            headers=headers,
            json=payload,
            timeout=30
        )

        if response.status_code != 200:
            print(f"API 调用失败: {response.status_code}", file=sys.stderr)
            print(f"响应内容: {response.text}", file=sys.stderr)
            return None

        result = response.json()

        # 检查响应格式
        if "code" in result and result["code"] == 200:
            if "data" in result and len(result["data"]) > 0:
                task_id = result["data"][0].get("task_id")
                if task_id:
                    print(f"任务已提交，task_id: {task_id}", file=sys.stderr)
                    return task_id

        print(f"未预期的响应格式: {result}", file=sys.stderr)
        return None

    except requests.exceptions.Timeout:
        print("API 调用超时", file=sys.stderr)
        return None
    except requests.exceptions.RequestException as e:
        print(f"API 调用出错: {e}", file=sys.stderr)
        return None
    except json.JSONDecodeError as e:
        print(f"JSON 解析失败: {e}", file=sys.stderr)
        return None


def poll_task_status(api_key: str, task_id: str, max_wait: int = 180) -> Optional[str]:
    """轮询异步任务状态，获取图像 URL"""
    start_time = time.time()
    poll_interval = 3  # 每3秒检查一次

    while time.time() - start_time < max_wait:
        time.sleep(poll_interval)

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        # 新 API 端点：添加 language=zh 参数
        status_url = f"{TASK_STATUS_URL}/{task_id}?language=zh"

        try:
            response = requests.get(status_url, headers=headers, timeout=30)

            if response.status_code == 200:
                result = response.json()

                status = result.get("status")

                if status == "completed":
                    # 新响应格式：result["result"]["images"][0]["url"][0]
                    images = result.get("result", {}).get("images", [])
                    if images and len(images) > 0:
                        urls = images[0].get("url", [])
                        if urls and len(urls) > 0:
                            image_url = urls[0]
                            print(f"图像生成完成: {image_url}", file=sys.stderr)
                            return image_url

                    # 兼容旧格式
                    image_url = result.get("image_url") or result.get("url")
                    if image_url:
                        print(f"图像生成完成: {image_url}", file=sys.stderr)
                        return image_url

                    print(f"任务完成但未找到图片 URL: {result}", file=sys.stderr)
                    return None

                elif status == "failed":
                    error_msg = result.get("error", "未知错误")
                    print(f"任务失败: {error_msg}", file=sys.stderr)
                    return None

                elif status == "processing" or status == "submitted":
                    print(f"任务处理中...", file=sys.stderr)
                    continue

            elif response.status_code == 404:
                print(f"任务不存在", file=sys.stderr)
                return None

        except Exception as e:
            print(f"轮询任务状态出错: {e}", file=sys.stderr)

    print("等待任务完成超时", file=sys.stderr)
    return None


def generate_image(api_key: str, prompt: str) -> Optional[str]:
    """生成单张图像"""
    # 提交任务
    task_id = submit_image_task(api_key, prompt)

    if not task_id:
        return None

    # 轮询等待结果
    image_url = poll_task_status(api_key, task_id)

    return image_url


def generate_images(article: str, image_plan: Optional[Dict] = None) -> Dict:
    """
    为文章生成配图

    Args:
        article: 文章内容
        image_plan: 配图方案（可选），包含 details 列表，每项包含 position 和 content

    Returns:
        包含图片本地路径的字典
    """
    api_key = get_api_key()
    title = extract_article_title(article)
    output_dir = get_output_dir(title)

    # 使用外部传入的配图方案，或默认三张
    if image_plan and "details" in image_plan:
        details = image_plan["details"]
    else:
        # 默认三张：开头、中间、结尾
        segments = split_article(article)
        positions = ["开头", "中间", "结尾"]
        details = [
            {"position": pos, "content": seg}
            for pos, seg in zip(positions, segments)
        ]

    results = []

    for detail in details:
        position = detail.get("position", "未知")
        content = detail.get("content", "")

        if not content or not content.strip():
            print(f"警告: {position}部分内容为空，跳过生成", file=sys.stderr)
            results.append({"index": len(results) + 1, "position": position, "path": None, "status": "skipped"})
            continue

        print(f"正在生成 {position} 部分图像...", file=sys.stderr)

        # 构建 prompt
        prompt = build_prompt(content, position)

        # 生成图像
        image_url = generate_image(api_key, prompt)

        if image_url:
            # 生成文件名
            index = len(results) + 1
            filename = f"{index}_{position}_{uuid.uuid4().hex[:8]}.png"
            save_path = os.path.join(output_dir, filename)

            # 下载并保存图片
            if download_image(image_url, save_path):
                results.append({"index": index, "position": position, "path": save_path, "url": image_url, "status": "success"})
                print(f"{position} 图像生成成功: {save_path}", file=sys.stderr)
            else:
                results.append({"index": index, "position": position, "path": None, "url": image_url, "status": "failed"})
                print(f"{position} 图像下载失败", file=sys.stderr)
        else:
            results.append({"index": len(results) + 1, "position": position, "path": None, "url": None, "status": "failed"})
            print(f"{position} 图像生成失败", file=sys.stderr)

        # 避免 API 限流
        time.sleep(2)

    return {"images": results, "output_dir": output_dir}


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法: python generate_images.py \"文章内容\"", file=sys.stderr)
        print("或: python generate_images.py -f article.txt", file=sys.stderr)
        print("或: python generate_images.py -f article.txt -p '{\"details\":[...]}'", file=sys.stderr)
        sys.exit(1)

    # 读取文章内容
    article = ""
    image_plan = None

    if sys.argv[1] == "-f" and len(sys.argv) > 2:
        # 从文件读取
        article_file = sys.argv[2]
        try:
            with open(article_file, "r", encoding="utf-8") as f:
                article = f.read()
        except FileNotFoundError:
            print(f"文件不存在: {article_file}", file=sys.stderr)
            sys.exit(1)
        except IOError as e:
            print(f"读取文件出错: {e}", file=sys.stderr)
            sys.exit(1)

        # 检查是否有 -p 参数传入配图方案
        if "-p" in sys.argv:
            try:
                p_idx = sys.argv.index("-p")
                if p_idx + 1 < len(sys.argv):
                    image_plan = json.loads(sys.argv[p_idx + 1])
            except json.JSONDecodeError as e:
                print(f"配图方案 JSON 解析失败: {e}", file=sys.stderr)
    else:
        # 从命令行参数读取
        article = sys.argv[1]

    if not article.strip():
        print("文章内容不能为空", file=sys.stderr)
        sys.exit(1)

    # 生成图像
    result = generate_images(article, image_plan)

    # 输出结果
    print("\n=== 生成结果 ===")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    # 检查是否有失败的
    failed = [img for img in result["images"] if img["status"] == "failed"]
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()