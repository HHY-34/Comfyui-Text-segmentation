import re
import hashlib
import random
import requests
import json

class TextSplitterNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"multiline": True}),
            },
        }

    RETURN_TYPES = ("LIST",)
    RETURN_NAMES = ("split_text_list",)
    FUNCTION = "split_text"
    CATEGORY = "text_processing"

    def split_text(self, text):
        # 使用正则表达式分割多种分镜格式：
        # 1. 中文数字：分镜一、分镜二...
        # 2. 阿拉伯数字：分镜1、分镜2...
        # 3. 字母编号：分镜A、分镜B...
        # 4. 混合格式：场景1、镜头A等
        pattern = r'(分镜[一二三四五六七八九十]+|分镜\d+|分镜[A-Z]|场景\d+|镜头[A-Z])'
        parts = re.split(pattern, text)
        
        # 合并分隔符和内容
        result = []
        for i in range(1, len(parts), 2):
            if i+1 < len(parts):
                result.append(f"{parts[i]}{parts[i+1]}")
            else:
                result.append(parts[i])
        
        # 限制最多50个分割结果
        limited_result = result[:50]
        return (limited_result,)

class BaiduTranslateNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"multiline": True}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("translated_text",)
    FUNCTION = "translate_text"
    CATEGORY = "text_processing"

    def translate_text(self, text):
        # Baidu Translate API credentials
        appid = '20250728002417797'
        secret_key = 'EaJ7n0Epua9ZRhspbiE5'
        
        # API parameters
        salt = str(random.randint(32768, 65536))
        sign = hashlib.md5((appid + text + salt + secret_key).encode('utf-8')).hexdigest()
        
        # API request
        url = 'https://fanyi-api.baidu.com/api/trans/vip/translate'
        params = {
            'q': text,
            'from': 'zh',
            'to': 'en',
            'appid': appid,
            'salt': salt,
            'sign': sign
        }
        
        try:
            response = requests.get(url, params=params)
            result = json.loads(response.text)
            if 'trans_result' in result:
                translated = '\n'.join([item['dst'] for item in result['trans_result']])
                return (translated,)
            else:
                return (f"Error: {result.get('error_msg', 'Unknown error')}",)
        except Exception as e:
            return (f"API request failed: {str(e)}",)

class ListIndexNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "list": ("LIST",),
                "index": ("INT", {"default": 0, "min": 0}),
            },
        }

    RETURN_TYPES = ("STRING", "INT")
    RETURN_NAMES = ("item", "index")
    FUNCTION = "get_item_by_index"
    CATEGORY = "text_processing"

    def get_item_by_index(self, list, index):
        try:
            return (list[index], index)
        except IndexError:
            return (f"Error: Index {index} out of range for list length {len(list)}", index)

NODE_CLASS_MAPPINGS = {
    "TextSplitterNode": TextSplitterNode,
    "BaiduTranslateNode": BaiduTranslateNode,
    "ListIndexNode": ListIndexNode
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "TextSplitterNode": "Text Splitter",
    "BaiduTranslateNode": "Baidu Translator",
    "ListIndexNode": "List Index Lookup"
}
