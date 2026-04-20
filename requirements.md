# 桌面版 PSD-tools 工具需求文档

## 1. 背景与目标
本项目目标是提供一个桌面可视化工具，具备 PSD 解析、图层处理与 JSON 导出能力：

1. 解析 PSD 并预览
2. 查看并重命名图层
3. 一键切图并导出资源包（图片 + JSON）
4. 基于导出的资源包在 Cocos Creator 3.x 中生成预制体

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
9. 提供 Cocos Creator 3.x 扩展方案，将资源包导入为 prefab（可作为 P1 实现）

### 3.2 MVP 默认技术方案与边界

1. 桌面技术形态默认采用 `Python + PySide6/Qt`。
2. PSD 解析与切图默认基于 `psd-tools + Pillow` 实现：
   - `psd-tools` 负责 PSD 文件解析、图层树读取、图层合成与基础像素数据获取。
   - `Pillow` 负责预览图生成、PNG 裁剪、图片编码与资源写入。
   - `zipfile` 负责生成最终资源包 zip。
3. 数据模型建议使用 `dataclasses` 或 `pydantic` 定义内部 `LayerNode`、导出配置和 Cocos JSON 结构。
4. 桌面应用打包默认采用 `PyInstaller`。
5. 首版只支持单文件单会话；打开新的 PSD 时替换当前工作区，并在存在未导出修改时提示用户。
6. PSD 基础支持范围：
   - 支持读取普通图层、图层组、文本图层、Shape、Smart Object 的基础信息。
   - 蒙版、裁剪组、图层效果、Adjustment Layer 首版不保证完整还原；允许解析展示，但导出前需要给出能力限制提示。
7. 性能目标：200MB 以内 PSD 在常见开发机上应能完成基础解析与展示；若耗时较长，需要展示加载状态与可读错误。
8. 非 MVP 范围：
   - 多文件项目管理
   - 完整撤销/重做历史
   - 图层显隐联动预览
   - 搜索、筛选、高级图层编辑
   - 完整 Photoshop 特效还原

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
4. 打开新 PSD 前，如果当前会话存在未导出重命名或配置变更，需要提示用户确认是否丢弃。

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

展示规则：

1. 图层树展示所有解析到的图层和图层组，包括隐藏图层和空组。
2. 首版支持展开/折叠，不要求搜索、筛选。
3. 内部操作以 `layerId` 作为稳定标识，避免重命名后丢失节点关联。
4. 画布预览首版为整图静态预览，支持基础缩放和平移；不要求选中图层高亮和显隐联动。

### 5.3 重命名

支持方式：

1. 单个图层重命名
2. 批量规则：
   - 前缀添加
   - 后缀添加
   - 字符替换（A -> B）

校验规则：

1. 同一项目内名称唯一
2. 非法字符默认自动清洗
3. 保留 `originalName` 以便回滚

默认命名规则：

1. 合法字符集为 `a-z`、`A-Z`、`0-9`、`_`。
2. 空格、中文、连字符、点号和其他非法字符默认替换为 `_`。
3. 连续 `_` 压缩为单个 `_`，首尾 `_` 去除。
4. 清洗后为空名时，自动生成 `layer_001`、`layer_002` 等兜底名称。
5. 名称冲突时默认自动追加数字后缀，例如 `name_1`、`name_2`，并在 UI 中提示发生过自动修正。
6. 批量重命名默认作用于“当前选中节点及其子树”；同时允许只作用于当前选中节点。
7. 提供“一键恢复原始命名”能力；首版不要求完整撤销/重做栈。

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
   - type：name 以 btn- 或 btn_ 开头是 button；kind in ("pixel","smartobject","shape","text") 是 sprite；否则 node。
   - image_file：只在 sprite 类型时输出。
   - children：有子图层时才会出现。

#### 2.1 JSON 默认规则

1. `elements` 为导出树的根节点数组，节点通过 `children` 递归表达层级，不使用平铺结构。
2. `id` 与 `name` 首版保持一致，均使用清洗后的 `currentName`。
3. 内部编辑状态仍需保留 `layerId` 与 `originalName`，但首版不强制写入导出 JSON。
4. `button` 类型优先级高于 `sprite`：如果名称匹配 `btn-` 或 `btn_` 前缀，则导出为 `button`。
5. 文本图层如果参与切图，首版按 `sprite` 栅格化导出。
6. `image_file` 只在实际产出图片的节点上输出，路径固定为 `images/<name>.png`。

#### 3. 坐标转换规则（核心）

PSD 与 Cocos 坐标系不同：

1. PSD：原点左上，Y 向下
2. Cocos：原点中心，Y 向上

计算逻辑：

1. 由 `bbox=[x1,y1,x2,y2]` 求中心点与尺寸
2. 先换算到“画布中心原点 + Y 向上”的绝对坐标
3. 再减去父节点坐标得到局部坐标
4. 局部坐标的父级基准为“导出树中的父节点”；如果中间 PSD 节点不参与导出，则相对最近的已导出父节点计算。
5. `cocos_anchor` 首版固定输出 `{ "x": 0.5, "y": 0.5 }`。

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
6. 默认导出所有可见 `sprite` 节点对应的 PNG。
7. 图层组默认作为结构节点，不单独导出合图。
8. 如果开启“仅导出组”，则只导出组对应的合成图；该选项优先级低于默认导出模式，可以作为次优先功能实现。
9. 如果开启“跳过文本图层”，文本节点只保留结构信息，不输出 `image_file`。
10. 支持“导出隐藏图层”选项：默认关闭；开启后，隐藏但具备像素内容的 `sprite` 节点也会导出 PNG，JSON 中仍保留 `visible=false`。
11. 导出阶段需要再次执行文件名冲突兜底，禁止覆盖已有图片，冲突时追加数字后缀。
12. 点击导出后由用户选择 zip 保存路径；系统在临时目录生成 `cocos_layout.json` 和 `images/`，再打包为 zip。
13. 默认采用整体失败策略：只要关键导出步骤失败，则不产出最终 zip，并展示错误列表。

### 5.6 Cocos Creator 3.x 预制体生成扩展

目标：基于桌面工具导出的 `cocos_layout.json + images/` 资源包，在 Cocos Creator 3.x 项目中自动生成可拖入场景的 prefab。

#### 1. 实现边界

1. 首选方案是在 Cocos Creator 3.x 内实现编辑器扩展，由扩展读取资源包并调用 Creator 编辑器能力生成 prefab。
2. 桌面端不直接手写 `.prefab` 和 `.meta` 文件。原因是 Creator 3.x 的 prefab 序列化结构、资源 UUID、SpriteFrame 引用和 `.meta` 内容与具体版本强相关，离线拼接容易出现版本兼容和资源引用丢失问题。
3. 桌面端继续负责稳定导出中间协议：`cocos_layout.json`、`images/`、zip 包，以及后续可能增加的导出报告。
4. Creator 扩展负责把中间协议转换为 Creator 项目资产：图片资源、SpriteFrame 引用、节点树和 prefab。
5. Creator 扩展可以在当前仓库内开发，采用 monorepo 结构管理，但必须与 Python 桌面端代码隔离。

#### 2. 仓库组织与开发方式

推荐在当前仓库新增独立目录：

```text
creator-extension/
├── package.json
├── tsconfig.json
├── source/
│   ├── main.ts
│   ├── importer.ts
│   ├── prefab-builder.ts
│   └── asset-resolver.ts
└── README.md
```

1. `creator-extension/` 是独立的 Node.js / TypeScript 项目，拥有自己的依赖、构建命令和 README。
2. Python 桌面端代码仍放在 `src/psd_tools_app/`，不得依赖 Creator 扩展运行时。
3. Creator 扩展不得依赖 Python 进程；它只读取桌面端导出的 zip、`cocos_layout.json` 和 `images/`。
4. `creator-extension/node_modules/`、`creator-extension/dist/`、临时同步目录和 Creator 本地缓存不得提交。
5. 本地调试时，可以将 `creator-extension/` 复制或软链接到测试 Cocos 项目的 `extensions/psd-tools-importer/` 目录。
6. 如果需要同步脚本，应只做复制、构建和清理，不应修改用户 Cocos 项目的业务资源。

#### 3. 推荐导入流程

1. 用户在 Cocos Creator 中打开菜单，例如 `Tools / PSD Tools / Import Layout Package`。
2. 用户选择桌面工具导出的 `export.zip` 或已解压目录。
3. 扩展解压并复制资源到项目目录，例如：

```text
assets/psd_generated/<psd_name>/
├── cocos_layout.json
└── images/
    ├── xxx.png
    └── ...
```

4. 扩展刷新 AssetDB，等待 PNG 被 Creator 导入并生成对应资源引用。
5. 扩展根据 `cocos_layout.json` 递归创建节点树。
6. 扩展保存 prefab，例如：

```text
assets/psd_generated/<psd_name>/<psd_name>.prefab
```

#### 4. JSON 到 Cocos 节点映射

1. 扩展创建一个根节点，建议命名为 `<psd_name>_root`，并设置 `UITransform` 尺寸为 `metadata.canvas_size`。
2. `type=node`：生成 `Node + UITransform`。
3. `type=sprite`：生成 `Node + UITransform + Sprite`。
4. `type=button`：生成 `Node + UITransform + Sprite + Button`，`button` 优先级高于 `sprite`。
5. `visible` 映射到 `node.active`。
6. `cocos_position` 直接映射到 `node.setPosition(x, y, 0)`，不再二次翻转坐标。
7. `cocos_size` 映射到 `UITransform.setContentSize(width, height)`。
8. `cocos_anchor` 映射到 `UITransform.setAnchorPoint(x, y)`。
9. `children` 按 JSON 层级递归挂载，保持 PSD 导出时的父子结构。

#### 5. 图片与资源引用

1. 节点存在 `image_file` 时，扩展根据路径找到导入后的图片资源。
2. 扩展必须使用 Creator 项目内的资源 UUID 或 SpriteFrame 引用设置 `Sprite.spriteFrame`，不能只把 `images/xxx.png` 字符串写入 prefab。
3. 图片导入和 SpriteFrame 查询需要在 AssetDB 刷新完成后执行。
4. 如果图片缺失、SpriteFrame 查询失败或资源尚未完成导入，需要给出可读错误，并中止 prefab 生成。

#### 6. 首版限制

1. 首版只要求支持 `node`、`sprite`、`button` 三种节点类型。
2. 文本图层默认仍按图片导入为 `sprite`；后续如果需要生成 `Label`，桌面端需额外导出文字内容、字号、颜色、对齐等信息。
3. 首版不要求自动生成 Widget、Layout、Mask、九宫格、Spine 等高级组件。
4. 首版不要求跨 Creator 大版本兼容；优先锁定一个 Creator 3.x 小版本进行验证，例如 3.8.x。
5. 扩展生成失败时不得破坏已有用户资源；建议输出到独立的 `assets/psd_generated/` 目录，并允许用户删除后重新导入。

## 6. 交互与错误处理

1. 解析、切图、打包导出等耗时操作需要展示进度或加载状态。
2. 错误提示需要面向用户可读，不直接暴露底层异常堆栈。
3. 对于不完整支持的 PSD 特性，应在导出前汇总提示，例如图层效果、蒙版、裁剪组可能无法完整还原。
4. 对自动清洗名称、自动追加后缀等非阻塞修正，需要在 UI 中给出提示，避免用户导出后才发现名称变化。
5. 导出失败时保留当前编辑状态，用户修正问题后可以再次导出。

## 7. 后续可扩展方向（非 MVP）

1. 图层搜索、筛选、类型过滤。
2. 选中图层 bbox 高亮、显隐联动预览。
3. 更丰富的 Cocos 类型推导，例如 `label`、`panel`、`spine`。
4. 支持自定义 JSON schema 和命名模板。
5. 支持导出报告，列出跳过、失败、自动修正的节点。
6. 支持项目会话保存与再次打开。
7. Cocos Creator 扩展支持更多组件推导，例如 `Label`、`Widget`、`Layout`、九宫格和自定义组件。
