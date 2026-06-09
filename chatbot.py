"""
Chatbot API 模块
负责 API 配置、调用、错误处理、连接测试
"""
import os
from typing import Optional, List, Dict, Tuple
from openai import OpenAI, APIError, APIConnectionError, AuthenticationError


def create_client(
    api_key: str,
    base_url: str
) -> Tuple[Optional[OpenAI], Optional[str]]:
    """
    创建 OpenAI 客户端
    返回 (client, error_msg)
    """
    if not api_key or not api_key.strip():
        return None, "API Key 不能为空"

    if not base_url or not base_url.strip():
        return None, "Base URL 不能为空"

    try:
        client = OpenAI(
            api_key=api_key.strip(),
            base_url=base_url.strip()
        )
        return client, None
    except Exception as e:
        return None, f"创建客户端失败: {str(e)}"


def test_connection(
    api_key: str,
    base_url: str,
    model: str
) -> Tuple[bool, str]:
    """
    测试 API 连接是否有效
    返回 (success, message)
    """
    client, err = create_client(api_key, base_url)
    if client is None:
        return False, err

    try:
        response = client.chat.completions.create(
            model=model.strip(),
            messages=[
                {"role": "system", "content": "你是一个测试助手。"},
                {"role": "user", "content": "说一句 OK 即可，不要多输出。"}
            ],
            max_tokens=10,
            temperature=0.0,
        )
        if response and response.choices:
            content = response.choices[0].message.content or ""
            return True, f"连接成功！模型响应: {content.strip()}"
        else:
            return False, "连接成功，但返回为空"
    except AuthenticationError:
        return False, "❌ 认证失败：API Key 无效或过期"
    except APIConnectionError:
        return False, "❌ 网络连接失败：无法连接到服务器，请检查网络和 Base URL"
    except APIError as e:
        return False, f"❌ API 返回错误：{str(e)}"
    except Exception as e:
        return False, f"❌ 未知错误：{str(e)}"


def chat_completion(
    client: OpenAI,
    model: str,
    messages: List[Dict[str, str]],
    temperature: float = 0.7,
    max_tokens: int = 4096
) -> Tuple[Optional[str], Optional[str]]:
    """
    调用聊天接口
    返回 (response_text, error_msg)
    """
    try:
        response = client.chat.completions.create(
            model=model.strip(),
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False
        )

        if not response or not response.choices:
            return None, "API 返回结果为空"

        content = response.choices[0].message.content
        if content is None:
            return None, "AI 返回内容为空"

        return content.strip(), None

    except AuthenticationError:
        return None, "❌ API Key 无效或未授权，请检查配置"
    except APIConnectionError:
        return None, "❌ 网络连接失败，请检查网络和 API 地址"
    except APIError as e:
        err_msg = str(e)
        if "429" in err_msg or "rate limit" in err_msg.lower():
            return None, "⏳ 请求频率过高，请稍后再试"
        elif "timeout" in err_msg.lower():
            return None, "⏰ 请求超时，请重试"
        else:
            return None, f"❌ API 调用错误: {err_msg}"
    except Exception as e:
        return None, f"❌ 发生未知错误: {str(e)}"


def load_from_env() -> Dict[str, str]:
    """从 .env 文件加载默认配置"""
    from dotenv import load_dotenv
    load_dotenv()
    return {
        "api_key": os.getenv("OPENAI_API_KEY", ""),
        "base_url": os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com"),
        "model": os.getenv("LLM_MODEL", "deepseek-chat"),
    }
