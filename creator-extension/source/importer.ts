import { mkdir, stat, copyFile } from "node:fs/promises";
import { join } from "node:path";

import { resolveSpriteFrames } from "./asset-resolver";
import { type EditorAdapter, projectAssetPath } from "./adapters/editor-adapter";
import { buildScenePayload } from "./prefab-builder";
import { countElements, readLayoutJson } from "./shared/layout";
import {
  copyDirectory,
  dbUrlJoin,
  defaultOutputName,
  ensurePathInsideAssets,
  fsPathToAssetsDbUrl,
  prepareInputPackage,
  relativeImageDbUrl,
  sanitizeAssetName,
} from "./shared/fs-utils";
import type { ImportedPackage, ImportPackageOptions, ImportPackageResult } from "./shared/types";

export async function importLayoutPackage(
  options: ImportPackageOptions,
  editor: EditorAdapter,
): Promise<ImportPackageResult> {
  if (!options.inputPath) {
    throw new Error("inputPath is required.");
  }

  const prepared = await prepareInputPackage(options.inputPath);
  try {
    const imported = await importPackageFiles(prepared.packageDir, options, editor);
    await editor.refreshAsset(imported.dbRootUrl);

    const spriteFrameBindings = await resolveSpriteFrames(
      imported.layout.elements,
      imported.imageDbUrls,
      editor,
    );
    const parentNodeUuid = resolveParentNodeUuid(options, editor);
    const payload = buildScenePayload(
      `${imported.name}_root`,
      imported.layout.metadata.canvas_size,
      imported.layout.elements,
      spriteFrameBindings,
      parentNodeUuid,
    );

    let rootNodeUuid: string | undefined;
    let parentNodeName: string | undefined;
    if (options.createSceneNodes !== false) {
      const sceneResult = await editor.executeSceneScript<{
        rootNodeUuid?: string;
        parentNodeUuid?: string;
        parentNodeName?: string;
      }>("buildLayoutNodeTree", [payload]);
      rootNodeUuid = sceneResult.rootNodeUuid;
      parentNodeName = sceneResult.parentNodeName;
    }

    return {
      name: imported.name,
      dbRootUrl: imported.dbRootUrl,
      fsRootPath: imported.fsRootPath,
      rootNodeUuid,
      parentNodeUuid,
      parentNodeName,
      nodeCount: countElements(imported.layout.elements) + 1,
      imageCount: imported.imageDbUrls.size,
      warnings: [],
    };
  } finally {
    await prepared.cleanup();
  }
}

function resolveParentNodeUuid(
  options: ImportPackageOptions,
  editor: EditorAdapter,
): string | undefined {
  if (options.parentNodeUuid) {
    return options.parentNodeUuid;
  }
  if (options.insertIntoSelectedNode === false) {
    return undefined;
  }
  return editor.getLastSelectedNodeUuid();
}

export async function importPackageFiles(
  packageDir: string,
  options: ImportPackageOptions,
  editor: EditorAdapter,
): Promise<ImportedPackage> {
  const layoutPath = join(packageDir, "cocos_layout.json");
  const imagesPath = join(packageDir, "images");
  await assertExists(layoutPath, "cocos_layout.json");
  await assertExists(imagesPath, "images directory");

  const layout = await readLayoutJson(layoutPath);
  const name = sanitizeAssetName(options.outputName ?? defaultOutputName(layout.metadata.psd_name));
  const projectPath = editor.getProjectPath();
  const outputBasePath = ensurePathInsideAssets(
    projectPath,
    options.outputBasePath ?? join(projectPath, "assets", "psd_generated"),
  );
  const dbRootUrl = dbUrlJoin(fsPathToAssetsDbUrl(projectPath, outputBasePath), name);
  const dbImageRoot = dbUrlJoin(dbRootUrl, "images");
  const fsRootPath = projectAssetPath(projectPath, dbRootUrl);
  const fsImagesPath = join(fsRootPath, "images");

  await mkdir(fsRootPath, { recursive: true });
  await copyFile(layoutPath, join(fsRootPath, "cocos_layout.json"));
  const copiedImages = await copyDirectory(imagesPath, fsImagesPath);

  const imageDbUrls = new Map<string, string>();
  for (const imagePath of copiedImages) {
    const dbUrl = relativeImageDbUrl(imagePath, fsImagesPath, dbImageRoot);
    imageDbUrls.set(dbUrl.replace(`${dbRootUrl}/`, ""), dbUrl);
  }

  return {
    name,
    dbRootUrl,
    fsRootPath,
    layout,
    imageDbUrls,
  };
}

async function assertExists(path: string, label: string): Promise<void> {
  try {
    await stat(path);
  } catch {
    throw new Error(`Missing ${label}: ${path}`);
  }
}
