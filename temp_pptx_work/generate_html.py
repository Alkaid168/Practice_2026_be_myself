#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成二分算法教学PPT的HTML页面 - 橙色主题大气简约风格
使用html2pptx兼容的HTML结构
"""

import json
import os
from pathlib import Path

from jinja2 import Template

def load_template():
    """加载HTML模板"""
    template_path = Path(__file__).parent / "template.html"
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
    return Template(template_content)

def enhance_slide_data(slide):
    """根据幻灯片类型增强数据，添加视觉元素"""
    data = {
        'id': slide['id'],
        'title': slide['title'],
        'type': slide['type'],
        'slide_class': '',
        'show_traffic_lights': False,
        'image_placeholder': False,
        'note': None,
        'code_description': '分析代码中的红绿灯逻辑和二分查找框架。'
    }

    # 添加副标题
    if 'subtitle' in slide:
        data['subtitle'] = slide['subtitle']

    # 添加内容
    if 'content' in slide:
        data['content'] = slide['content']

    # 根据类型设置属性
    if slide['type'] == 'cover':
        data['slide_class'] = 'cover-slide'

    elif slide['type'] == 'toc':
        data['slide_class'] = 'toc-slide'
        data['sections'] = slide.get('sections', [])

    elif slide['type'] == 'concept':
        # 概念页显示红绿灯可视化
        data['show_traffic_lights'] = True
        data['image_placeholder'] = slide.get('image_placeholder', True)

    elif slide['type'] == 'example':
        data['image_placeholder'] = slide.get('image_placeholder', True)
        data['note'] = '使用红绿灯法分析题目条件'

    elif slide['type'] == 'code':
        data['language'] = slide.get('language', 'cpp')
        data['code_description'] = slide.get('code_description',
            '关键点：二分查找框架、循环条件、边界处理。')

    elif slide['type'] == 'summary':
        data['note'] = '掌握核心思想，灵活应用'

    elif slide['type'] == 'advanced':
        data['note'] = '进阶内容，适合有一定基础的学习者'

    # 特殊处理：红绿灯相关页强制显示红绿灯
    if any(keyword in slide['title'] for keyword in ['红绿灯', '单调性', '分界线']):
        data['show_traffic_lights'] = True

    return data

def generate_html_files():
    """生成所有HTML文件"""
    # 读取大纲
    outline_path = Path(__file__).parent / "outline.json"
    with open(outline_path, 'r', encoding='utf-8') as f:
        slides = json.load(f)

    # 加载模板
    template = load_template()

    # 创建输出目录
    output_dir = Path(__file__).parent / "html_slides"
    output_dir.mkdir(exist_ok=True)

    # 生成每个幻灯片
    generated_files = []
    for slide in slides:
        # 增强数据
        data = enhance_slide_data(slide)

        # 渲染HTML
        try:
            html_content = template.render(**data)
        except Exception as e:
            print(f"渲染幻灯片 {slide['id']} 时出错: {e}")
            # 简单回退
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head><link rel="stylesheet" href="styles.css"></head>
            <body>
                <div class="slide">
                    <div class="slide-header">
                        <h1>{slide['title']}</h1>
                    </div>
                    <div class="content">
                        <div class="text-card">
                            <p>{slide.get('content', '')}</p>
                        </div>
                    </div>
                    <div class="footer">
                        <p>第 {slide['id']} 页</p>
                    </div>
                </div>
            </body>
            </html>
            """

        # 保存文件
        filename = f"slide_{slide['id']:02d}.html"
        filepath = output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        generated_files.append(str(filepath))
        print(f"已生成: {filename}")

    # 创建索引文件
    create_index_file(output_dir, slides)

    return generated_files

def create_index_file(output_dir, slides):
    """创建索引HTML文件，方便预览"""
    slide_count = len(slides)
    index_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>二分算法教学 - 幻灯片预览</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
            h1 {{ color: #e65100; }}
            .container {{ max-width: 1200px; margin: 0 auto; }}
            .slide-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; margin-top: 30px; }}
            .slide-preview {{ background: white; border: 2px solid #ffcc80; border-radius: 8px; padding: 15px; }}
            .slide-preview iframe {{ width: 100%; height: 225px; border: 1px solid #ddd; }}
            .slide-info {{ margin-top: 10px; }}
            .slide-title {{ font-weight: bold; color: #333; }}
            .slide-type {{ color: #666; font-size: 14px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>二分算法教学 - 幻灯片预览</h1>
            <p>共 {slide_count} 页幻灯片 · 橙色主题大气简约风格</p>
            <div class="slide-grid">
    """

    for slide in slides:
        slide_url = f"html_slides/slide_{slide['id']:02d}.html"
        index_content += f"""
                <div class="slide-preview">
                    <iframe src="{slide_url}" title="幻灯片 {slide['id']}"></iframe>
                    <div class="slide-info">
                        <div class="slide-title">第 {slide['id']} 页: {slide['title']}</div>
                        <div class="slide-type">类型: {slide['type']}</div>
                    </div>
                </div>
        """

    index_content += """
            </div>
            <div style="margin-top: 30px; color: #666; font-size: 14px;">
                <p>说明：此预览页用于检查幻灯片设计，实际PPT生成使用html2pptx转换。</p>
            </div>
        </div>
    </body>
    </html>
    """

    index_path = Path(__file__).parent / "index.html"
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(index_content)

    print(f"已创建预览文件: index.html")

def main():
    """主函数"""
    print("生成二分算法教学PPT HTML文件...")
    print("主题：橙色大气简约风格，html2pptx兼容")
    print(f"工作目录: {Path.cwd()}")

    try:
        files = generate_html_files()
        print(f"\n成功生成 {len(files)} 个HTML文件")
        print(f"文件保存在: {Path(__file__).parent / 'html_slides'}")
        print(f"打开 index.html 预览所有幻灯片")
        print("\n下一步：运行html2pptx转换脚本生成PPTX文件")

    except Exception as e:
        print(f"生成过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0

if __name__ == "__main__":
    exit(main())