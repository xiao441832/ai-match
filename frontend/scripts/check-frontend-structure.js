const fs = require('fs');
const path = require('path');

const corePages = [
  'index.html',
  'aiportrait.html',
  'wardrobe.html',
  'upload.html',
  'history.html',
  'colortest.html',
  'login.html'
];

const pagesDir = path.join(__dirname, '..', 'pages');
const scriptsDir = path.join(__dirname, '..', 'assets', 'js');
const offenders = [];
const inlineStyleOffenders = [];
const inlineStyleScriptOffenders = [];
const coreScripts = [
  'tryon-page.js',
  'wardrobe-page.js',
  'wardrobe-upload-page.js',
  'tryon-history-page.js'
];

for (const page of corePages) {
  const filePath = path.join(pagesDir, page);
  const html = fs.readFileSync(filePath, 'utf8');
  if (/<style\b/i.test(html)) {
    offenders.push(page);
  }
  const htmlWithoutScripts = html.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, '');
  if (/\sstyle=/i.test(htmlWithoutScripts)) {
    inlineStyleOffenders.push(page);
  }
}

for (const script of coreScripts) {
  const filePath = path.join(scriptsDir, script);
  const source = fs.readFileSync(filePath, 'utf8');
  if (/\sstyle=/i.test(source)) {
    inlineStyleScriptOffenders.push(script);
  }
}

if (offenders.length) {
  console.error(`核心页面仍包含内联 <style>：${offenders.join(', ')}`);
  process.exit(1);
}

if (inlineStyleOffenders.length) {
  console.error(`核心页面仍包含静态 style 属性：${inlineStyleOffenders.join(', ')}`);
  process.exit(1);
}

if (inlineStyleScriptOffenders.length) {
  console.error(`核心前端脚本模板仍包含 style 属性：${inlineStyleScriptOffenders.join(', ')}`);
  process.exit(1);
}

console.log('frontend structure OK');
