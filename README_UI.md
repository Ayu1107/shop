# 🎨 商品管理系统 UI 组件库文档

## 📋 目录结构

```
shop/
├── static/
│   ├── css/
│   │   ├── variables.css      # 设计系统变量（配色、字体、间距等）
│   │   ├── base.css           # 基础样式和重置
│   │   ├── components.css     # 通用组件样式
│   │   └── layout.css         # 布局样式
│   └── js/
│       └── main.js            # 主要JavaScript功能
├── templates/
│   ├── base.html              # 基础模板
│   ├── dashboard.html         # 首页仪表盘
│   ├── components_demo.html   # 组件展示页面
│   └── includes/
│       ├── navbar.html        # 顶部导航栏
│       └── sidebar.html       # 侧边栏导航
```

## 🎨 设计系统

### 配色方案

#### 主色调
- **Primary（主色）**: `#3b82f6` - 清爽蓝色，用于主要按钮、链接
- **Secondary（辅色）**: `#8b5cf6` - 紫罗兰色，用于次要元素

#### 功能色
- **Success（成功）**: `#10b981` - 绿色
- **Warning（警告）**: `#f59e0b` - 橙色
- **Danger（危险）**: `#ef4444` - 红色
- **Info（信息）**: `#06b6d4` - 青色

#### 中性色
- 从 `gray-50` (#f9fafb) 到 `gray-900` (#111827)

### 字体系统

- **字体家族**: 系统默认字体栈（包含中文支持）
- **字号**: xs(12px) ~ 4xl(36px)
- **字重**: normal(400), medium(500), semibold(600), bold(700)

### 间距系统

- 基于 `0.25rem` (4px) 倍数
- 从 `spacing-1` (4px) 到 `spacing-16` (64px)

### 圆角

- `sm`: 4px
- `md`: 6px
- `lg`: 8px
- `xl`: 12px
- `2xl`: 16px
- `full`: 9999px

### 阴影

- `shadow-sm`: 轻微阴影
- `shadow-md`: 中等阴影
- `shadow-lg`: 大阴影
- `shadow-xl`: 超大阴影
- `shadow-2xl`: 最大阴影

## 🧩 组件列表

### 1. 按钮组件 (`.btn`)

#### 基础用法
```html
<button class="btn btn-primary">主要按钮</button>
<button class="btn btn-secondary">次要按钮</button>
<button class="btn btn-success">成功按钮</button>
<button class="btn btn-warning">警告按钮</button>
<button class="btn btn-danger">危险按钮</button>
<button class="btn btn-outline">轮廓按钮</button>
<button class="btn btn-ghost">幽灵按钮</button>
```

#### 尺寸变体
```html
<button class="btn btn-primary btn-sm">小按钮</button>
<button class="btn btn-primary">默认按钮</button>
<button class="btn btn-primary btn-lg">大按钮</button>
```

#### 带图标
```html
<button class="btn btn-primary">
    <i class="fas fa-plus"></i> 添加商品
</button>
```

### 2. 表单组件

#### 输入框
```html
<div class="form-group">
    <label class="form-label form-label-required">商品名称</label>
    <input type="text" class="form-input" placeholder="请输入商品名称">
    <div class="form-feedback invalid-feedback">错误提示信息</div>
</div>
```

#### 下拉选择
```html
<div class="form-group">
    <label class="form-label">分类</label>
    <select class="form-select">
        <option>选项1</option>
        <option>选项2</option>
    </select>
</div>
```

#### 文本域
```html
<div class="form-group">
    <label class="form-label">描述</label>
    <textarea class="form-textarea" placeholder="请输入描述"></textarea>
</div>
```

#### 复选框/单选框
```html
<div class="form-check">
    <input type="checkbox" class="form-check-input" id="check1">
    <label class="form-check-label" for="check1">选项文字</label>
</div>
```

### 3. 卡片组件 (`.card`)

#### 基础卡片
```html
<div class="card">
    <div class="card-header">
        <h3 class="card-title">标题</h3>
    </div>
    <div class="card-body">
        内容区域
    </div>
    <div class="card-footer">
        底部区域
    </div>
</div>
```

#### 统计卡片
```html
<div class="stat-card" style="background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);">
    <div class="stat-card-title">总销售额</div>
    <div class="stat-card-value">¥128,456</div>
    <div class="stat-card-trend">
        <i class="fas fa-arrow-up"></i> 12.5% 较上月
    </div>
</div>
```

### 4. 表格组件 (`.table`)

```html
<div class="table-wrapper">
    <table class="table">
        <thead>
            <tr>
                <th>列1</th>
                <th>列2</th>
                <th>操作</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>数据1</td>
                <td>数据2</td>
                <td>
                    <div class="table-actions">
                        <button class="btn btn-sm btn-primary">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-sm btn-danger">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </td>
            </tr>
        </tbody>
    </table>
</div>
```

### 5. 徽章组件 (`.badge`)

```html
<span class="badge badge-primary">主要</span>
<span class="badge badge-success">成功</span>
<span class="badge badge-warning">警告</span>
<span class="badge badge-danger">危险</span>
<span class="badge badge-info">信息</span>
<span class="badge badge-gray">默认</span>
```

### 6. 提示框组件 (`.alert`)

```html
<div class="alert alert-success">
    <i class="fas fa-check-circle"></i> 成功消息
</div>
<div class="alert alert-warning">
    <i class="fas fa-exclamation-triangle"></i> 警告消息
</div>
<div class="alert alert-danger">
    <i class="fas fa-times-circle"></i> 错误消息
</div>
<div class="alert alert-info">
    <i class="fas fa-info-circle"></i> 信息消息
</div>
```

### 7. 分页组件 (`.pagination`)

```html
<div class="pagination">
    <button class="pagination-item"><i class="fas fa-chevron-left"></i></button>
    <button class="pagination-item active">1</button>
    <button class="pagination-item">2</button>
    <button class="pagination-item">3</button>
    <button class="pagination-item"><i class="fas fa-chevron-right"></i></button>
</div>
```

### 8. 面包屑导航 (`.breadcrumb`)

```html
<nav class="breadcrumb">
    <span class="breadcrumb-item"><i class="fas fa-home"></i> 首页</span>
    <span class="breadcrumb-item">商品管理</span>
    <span class="breadcrumb-item active">商品列表</span>
</nav>
```

### 9. 加载动画 (`.spinner`)

```html
<div class="spinner"></div>
<div class="spinner spinner-sm"></div>
```

### 10. 空状态组件 (`.empty-state`)

```html
<div class="empty-state">
    <div class="empty-state-icon">
        <i class="fas fa-inbox"></i>
    </div>
    <h3 class="empty-state-title">暂无数据</h3>
    <p class="empty-state-desc">描述文字</p>
    <button class="btn btn-primary">操作按钮</button>
</div>
```

### 11. 搜索框组件 (`.search-box`)

```html
<div class="search-box">
    <i class="fas fa-search search-box-icon"></i>
    <input type="text" class="search-box-input" placeholder="搜索...">
</div>
```

## 📐 布局系统

### 侧边栏 (`.sidebar`)

- 默认宽度: 260px
- 折叠后宽度: 80px
- 使用 `#sidebarToggle` 切换折叠状态

### 顶部导航栏 (`.navbar`)

- 高度: 64px
- 粘性定位在顶部

### 主内容区 (`.page-content`)

- 自动计算左边距（侧边栏宽度）
- 最小高度: 100vh - navbar高度

### 网格系统 (`.grid`)

```html
<div class="grid grid-cols-2">...</div>  <!-- 2列 -->
<div class="grid grid-cols-3">...</div>  <!-- 3列 -->
<div class="grid grid-cols-4">...</div>  <!-- 4列 -->
```

## 🎬 JavaScript 功能

### Toast 提示

```javascript
showToast('操作成功！', 'success');  // 成功提示
showToast('请注意检查！', 'warning'); // 警告提示
showToast('操作失败！', 'danger');   // 错误提示
showToast('这是一条信息', 'info');   // 信息提示
```

### 模态框

```javascript
openModal('modalId');   // 打开模态框
closeModal(modalEl);    // 关闭模态框
```

### 确认对话框

```javascript
if (confirmDelete()) {
    // 执行删除操作
}
```

### 图片预览

```javascript
previewImage(inputElement);
```

### 格式化函数

```javascript
formatCurrency(12345.67);  // ¥12,345.67
formatDate(new Date());    // 2024-11-15
formatDateTime(new Date()); // 2024-11-15 14:30
```

## 🚀 快速开始

### 1. 启动开发服务器

```bash
python manage.py runserver
```

### 2. 访问页面

- **首页仪表盘**: http://localhost:8000/
- **组件展示页**: http://localhost:8000/components/

### 3. 创建新页面

```html
{% extends 'base.html' %}

{% block title %}页面标题{% endblock %}

{% block content %}
    <!-- 页面头部 -->
    <div class="page-header">
        <h1 class="page-title">页面标题</h1>
        <p class="page-description">页面描述</p>
    </div>
    
    <!-- 页面内容 -->
    <div class="card">
        <div class="card-body">
            您的内容...
        </div>
    </div>
{% endblock %}
```

## 📱 响应式设计

- **桌面端**: >= 1024px
- **平板端**: 768px ~ 1023px
- **移动端**: < 768px

系统自动适配，侧边栏在移动端会隐藏，点击菜单按钮显示。

## 🎨 自定义主题

修改 `static/css/variables.css` 中的变量即可：

```css
:root {
    --color-primary: #your-color;  /* 修改主色调 */
    --font-family-base: your-font; /* 修改字体 */
    /* ... 其他变量 */
}
```

## 📝 注意事项

1. **图标库**: 使用 Font Awesome 6.4.0
2. **浏览器兼容**: 现代浏览器 (Chrome, Firefox, Safari, Edge)
3. **禁用按钮**: 添加 `disabled` 属性
4. **表单验证**: 添加 `.needs-validation` 类启用验证
5. **响应式**: 所有组件均支持响应式设计

## 🔧 下一步

现在UI组件库已经完成，您可以：

1. 开始创建商品管理模块（models, views, urls）
2. 使用这些组件构建实际的业务页面
3. 根据需要添加更多自定义组件

需要帮助吗？随时告诉我！😊
