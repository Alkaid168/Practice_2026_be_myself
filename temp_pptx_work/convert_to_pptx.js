#!/usr/bin/env node
/**
 * 二分算法教学PPT转换脚本
 * 将HTML幻灯片转换为PPTX格式
 * 使用html2pptx.js + Playwright工作流
 */

const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs').promises;

// 动态加载html2pptx模块
let html2pptx;
try {
    // 尝试加载同目录下的html2pptx.js
    html2pptx = require('./html2pptx');
} catch (error) {
    console.error('无法加载html2pptx模块:', error.message);
    console.error('请确保html2pptx.js文件在当前目录');
    process.exit(1);
}

async function convertToPptx() {
    console.log('开始转换二分算法教学PPT...');
    console.log('主题：橙色大气简约风格');
    console.log('========================');

    // 创建PPTX实例
    const pptx = new pptxgen();

    // 设置PPT属性
    pptx.layout = 'LAYOUT_16x9';  // 16:9比例，必须与HTML尺寸匹配
    pptx.author = '算法竞赛教练';
    pptx.title = '二分算法：红绿灯法教学';
    pptx.subject = '算法竞赛入门教程';
    pptx.company = '算法教学团队';

    // 设置默认字体
    pptx.defineSlideMaster({
        title: 'MASTER_SLIDE',
        background: { color: 'FFFFFF' },  // 白色背景
        objects: [
            // 可选的母版元素
        ]
    });

    // HTML幻灯片目录
    const htmlDir = path.join(__dirname, 'html_slides');
    const outputFile = path.join(__dirname, '..', 'PPTX', 'test003.pptx');

    try {
        // 确保输出目录存在
        const outputDir = path.dirname(outputFile);
        await fs.mkdir(outputDir, { recursive: true });

        // 读取HTML文件并按编号排序
        const files = await fs.readdir(htmlDir);
        const slideFiles = files
            .filter(f => f.startsWith('slide_') && f.endsWith('.html'))
            .sort((a, b) => {
                const numA = parseInt(a.match(/slide_(\d+)\.html/)[1]);
                const numB = parseInt(b.match(/slide_(\d+)\.html/)[1]);
                return numA - numB;
            });

        console.log(`找到 ${slideFiles.length} 个HTML幻灯片文件`);

        // 逐页转换
        for (let i = 0; i < slideFiles.length; i++) {
            const filename = slideFiles[i];
            const slidePath = path.join(htmlDir, filename);
            const slideNum = i + 1;

            console.log(`转换第 ${slideNum}/${slideFiles.length} 页: ${filename}`);

            try {
                // 使用html2pptx转换HTML到PPTX
                const { slide, placeholders } = await html2pptx(slidePath, pptx);

                // 可选：为占位符添加图表（如果需要）
                if (placeholders && placeholders.length > 0) {
                    // 示例：可以在这里添加图表
                    // 对于二分算法教学，可能不需要图表
                    console.log(`  检测到 ${placeholders.length} 个占位符`);
                }

                // 设置幻灯片编号（可选）
                slide.slideNumber = { x: 0.5, y: 7.2, w: 1, h: 0.3, fontSize: 12, color: '666666' };

            } catch (error) {
                console.error(`  转换失败: ${error.message}`);
                // 创建空白幻灯片作为后备
                const slide = pptx.addSlide();
                slide.addText(`幻灯片 ${slideNum}: 转换失败`, {
                    x: 1, y: 2, w: 8, h: 1,
                    fontSize: 24,
                    color: 'FF0000'
                });
                slide.addText(filename, {
                    x: 1, y: 3, w: 8, h: 1,
                    fontSize: 18,
                    color: '666666'
                });
            }

            // 进度显示
            if ((slideNum % 5 === 0) || slideNum === slideFiles.length) {
                console.log(`  进度: ${slideNum}/${slideFiles.length}`);
            }
        }

        // 保存PPTX文件
        console.log('\n保存PPTX文件...');
        await pptx.writeFile({ fileName: outputFile });

        const fileSize = (await fs.stat(outputFile)).size;
        console.log('========================');
        console.log('转换完成！');
        console.log(`输出文件: ${outputFile}`);
        console.log(`文件大小: ${(fileSize / 1024 / 1024).toFixed(2)} MB`);
        console.log(`幻灯片数量: ${slideFiles.length}`);
        console.log('========================');

        // 验证文件
        try {
            const stats = await fs.stat(outputFile);
            if (stats.size > 0) {
                console.log('✅ 文件生成成功，大小正常');
            } else {
                console.warn('⚠️  文件大小可能异常，请检查');
            }
        } catch (verifyError) {
            console.error('❌ 文件验证失败:', verifyError.message);
        }

    } catch (error) {
        console.error('转换过程中出现错误:', error);
        process.exit(1);
    }
}

// 错误处理
process.on('unhandledRejection', (error) => {
    console.error('未处理的Promise拒绝:', error);
    process.exit(1);
});

// 运行转换
if (require.main === module) {
    convertToPptx().catch(error => {
        console.error('转换失败:', error);
        process.exit(1);
    });
}

module.exports = { convertToPptx };