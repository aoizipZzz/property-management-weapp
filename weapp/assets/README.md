# 微信小程序图标资源说明

## 目录用途

本目录存放微信小程序底部 TabBar 导航所需的图标文件。

## 所需文件清单

请按以下清单准备图标文件并放入此目录：

| 文件名 | 用途 | 状态 |
|--------|------|------|
| `home.png` | 首页 - 未选中状态 | ❌ 待补充 |
| `home-active.png` | 首页 - 选中状态 | ❌ 待补充 |
| `order.png` | 工单 - 未选中状态 | ❌ 待补充 |
| `order-active.png` | 工单 - 选中状态 | ❌ 待补充 |
| `scan.png` | 扫码 - 未选中状态 | ❌ 待补充 |
| `scan-active.png` | 扫码 - 选中状态 | ❌ 待补充 |
| `user.png` | 我的 - 未选中状态 | ❌ 待补充 |
| `user-active.png` | 我的 - 选中状态 | ❌ 待补充 |

## 图标规范

- **尺寸**：81px × 81px
- **格式**：PNG
- **背景**：透明背景
- **色彩建议**：
  - 未选中状态：灰色系（如 `#999999`）
  - 选中状态：主题蓝色系（如 `#409EFF`）
- **风格**：线条风格或面性风格均可，但整套图标需保持风格统一

## 引用位置

这些图标在 `app.json` 的 `tabBar.list` 中配置：

```json
{
  "tabBar": {
    "list": [
      {
        "pagePath": "pages/index/index",
        "text": "首页",
        "iconPath": "assets/home.png",
        "selectedIconPath": "assets/home-active.png"
      },
      {
        "pagePath": "pages/workorder/workorder",
        "text": "工单",
        "iconPath": "assets/order.png",
        "selectedIconPath": "assets/order-active.png"
      },
      {
        "pagePath": "pages/scan/scan",
        "text": "扫码",
        "iconPath": "assets/scan.png",
        "selectedIconPath": "assets/scan-active.png"
      },
      {
        "pagePath": "pages/profile/profile",
        "text": "我的",
        "iconPath": "assets/user.png",
        "selectedIconPath": "assets/user-active.png"
      }
    ]
  }
}
```

## 获取图标途径

1. **Iconfont 阿里巴巴矢量图标库**：https://www.iconfont.cn/
   - 搜索：首页、工单、扫码、我的
   - 下载 PNG 格式并调整尺寸和颜色

2. **自制图标**：使用 Figma、Sketch、Photoshop 等设计工具绘制

3. **开源图标库**：如 Remix Icon、Feather Icons 等，导出所需尺寸

> **注意**：缺少图标文件时，微信开发者工具会在编译时提示 `iconPath` 找不到，TabBar 将显示空白图标。
