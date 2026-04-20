# PSD Tools Importer

Cocos Creator 3.x editor extension for importing PSD Tools export packages.

## What It Does

The extension reads a package exported by the desktop app:

```text
export.zip
├── cocos_layout.json
└── images/
    ├── xxx.png
    └── ...
```

It copies the files into the current Cocos project, refreshes AssetDB, resolves SpriteFrame UUIDs, and asks the scene script to generate a node tree in the current scene.

Prefab saving is intentionally isolated behind an adapter because Creator prefab creation APIs/messages vary by 3.x patch version. First verify node-tree generation in Creator 3.8.x, then wire the save step for the exact target version.

## Development

```bash
cd creator-extension
npm install
npm run build
npm test
```

For local Creator testing, copy or symlink this directory into a Cocos project:

```text
<cocos-project>/extensions/psd-tools-importer
```

Then run `npm install && npm run build` inside that extension directory and reload Creator.

## Editor Entry

Use `Extension / PSD Tools / Import Layout Package` to open the panel.

The extension can also receive the public message `import-package` with:

```ts
Editor.Message.request('psd-tools-importer', 'import-package', {
  inputPath: '/path/to/export.zip',
  outputName: 'design'
});
```
