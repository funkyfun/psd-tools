# 桌面版 PSD-tools 工具需求文档

## 1. 背景与目标
本项目目标是提供一个桌面可视化工具，具备 PSD 解析、图层处理与 JSON 导出能力：

1. 解析 PSD 并预览
2. 查看并重命名图层
3. 一键切图并导出资源包（图片 + JSON）

## 2. 目标用户

1. UI 设计还原工程师
2. Cocos 前端/客户端开发
3. 技术美术（TA）

## 3. MVP 范围

### 3.1 必须功能（P0）

1. PSD 文件上传
2. PSD 图层树解析（包含名称、类型、可见性、bbox、层级关系）
3. 画布预览（整图）
4. 图层列表展示（树形）
5. 图层重命名（单个编辑 + 批量规则）
6. 重命名冲突校验（禁止重名，或自动追加后缀）
7. 切图（导出 PNG 资源）
8. 一键导出资源包（`cocos_layout.json` + `images/`）

## 4. 用户流程

1. 用户进入页面并打开 PSD
2. 系统完成解析并展示：
   - 左侧图层树
   - 右侧 PSD 预览
3. 用户在图层树中修改名称（单个或批量）
4. 系统实时校验命名冲突
5. 用户点击“导出资源”
6. 系统执行切图并生成资源目录


## 5. 功能需求细化

### 5.1 上传与解析

1. 支持 `.psd` 扩展名校验
2. 单文件大小限制（MVP 建议：<= 200MB）
3. 解析失败给出明确错误提示（损坏文件/不支持版本）

### 5.2 图层树
解析 psd 得到的节点数据，目的：拿到完整层级和几何信息，作为后续改名、切图、布局生成的基准数据。
每个节点至少包含：

- `layerId`
- `originalName`
- `currentName`
- `kind`
- `visible`
- `bbox`
- `children`

### 5.3 重命名

支持方式：

1. 单个图层重命名
2. 批量规则：
   - 前缀添加
   - 后缀添加
   - 字符替换（A -> B）

校验规则：

1. 同一项目内名称唯一
2. 非法字符处理（可配置为禁止或自动清洗）
3. 保留 `originalName` 以便回滚

### 5.4 导出 JSON
目的：导出供给 cocos 解析和使用的节点信息 json 文件
#### 1. 导出文件名固定为 `cocos_layout.json`
#### 2. 输出结构
```json
{
  "metadata": {
    "psd_name": "design.psd",
    "canvas_size": {
      "width": 1920,
      "height": 1080
    },
    "generated_at": "2026-04-18T20:30:12.345678",
    "version": "2.0.0-minimal"
  },
  "elements": [
    {
      "id": "btn_login",
      "name": "btn_login",
      "type": "button",
      "visible": true,
      "cocos_position": { "x": -120.5, "y": 320.0 },
      "cocos_size": { "width": 220, "height": 64 },
      "cocos_anchor": { "x": 0.5, "y": 0.5 },
      "children": [
        {
          "id": "icon_user",
          "name": "icon_user",
          "type": "sprite",
          "visible": true,
          "cocos_position": { "x": -60.0, "y": 0.0 },
          "cocos_size": { "width": 24, "height": 24 },
          "cocos_anchor": { "x": 0.5, "y": 0.5 },
          "image_file": "images/icon_user.png"
        }
      ]
    }
  ]
}
```
   - type：name 以 btn- 开头是 button；kind in ("pixel","smartobject","shape") 是 sprite；否则 node。
   - image_file：只在 sprite 类型时输出。
   - children：有子图层时才会出现。

#### 3. 坐标转换规则（核心）

PSD 与 Cocos 坐标系不同：

1. PSD：原点左上，Y 向下
2. Cocos：原点中心，Y 向上

计算逻辑：

1. 由 `bbox=[x1,y1,x2,y2]` 求中心点与尺寸
2. 先换算到“画布中心原点 + Y 向上”的绝对坐标
3. 再减去父节点坐标得到局部坐标

结果：子节点在 Cocos 中保持和 PSD 相同的视觉层级关系与位置关系。


### 5.5 切图与资源导出

1. 切图规则基于可见图层，默认导出 PNG。
2. 支持配置切图选项：
   - 是否跳过文本图层
   - 是否仅导出组
   - 命名策略（保留名称 / 自动重命名）
3. 切图输出目录固定为 `images/`。
4. 资源导出为 zip，最小结构：

```text
export.zip
├── cocos_layout.json
└── images/
    ├── xxx.png
    └── ...
```

5. 导出失败时需返回可读错误（例如：图层特效依赖缺失、磁盘空间不足、文件损坏）。

