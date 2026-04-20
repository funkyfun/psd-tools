import { copyFile, mkdir, readdir, rm, stat } from "node:fs/promises";
import { basename, dirname, extname, join, normalize, relative, resolve, sep } from "node:path";
import { tmpdir } from "node:os";

import AdmZip from "adm-zip";

export function sanitizeAssetName(name: string): string {
  const cleaned = name
    .replace(/\.[^.]+$/, "")
    .replace(/[^a-zA-Z0-9_]+/g, "_")
    .replace(/_+/g, "_")
    .replace(/^_+|_+$/g, "");
  return cleaned || "psd_layout";
}

export function dbUrlJoin(...parts: string[]): string {
  return parts
    .join("/")
    .replace(/\\/g, "/")
    .replace(/\/+/g, "/")
    .replace("db:/", "db://");
}

export async function prepareInputPackage(inputPath: string): Promise<{
  packageDir: string;
  cleanup: () => Promise<void>;
}> {
  const info = await stat(inputPath);
  if (info.isDirectory()) {
    return {
      packageDir: inputPath,
      cleanup: async () => {},
    };
  }

  if (extname(inputPath).toLowerCase() !== ".zip") {
    throw new Error(`Unsupported package input: ${inputPath}`);
  }

  const packageDir = join(tmpdir(), `psd-tools-import-${Date.now()}`);
  await mkdir(packageDir, { recursive: true });
  const zip = new AdmZip(inputPath);
  zip.extractAllTo(packageDir, true);
  return {
    packageDir,
    cleanup: async () => {
      await rm(packageDir, { recursive: true, force: true });
    },
  };
}

export async function copyDirectory(sourceDir: string, targetDir: string): Promise<string[]> {
  const copied: string[] = [];
  await mkdir(targetDir, { recursive: true });

  for (const entry of await readdir(sourceDir)) {
    const source = join(sourceDir, entry);
    const target = join(targetDir, entry);
    const info = await stat(source);
    if (info.isDirectory()) {
      copied.push(...(await copyDirectory(source, target)));
    } else {
      await mkdir(dirname(target), { recursive: true });
      await copyFile(source, target);
      copied.push(target);
    }
  }

  return copied;
}

export function relativeImageDbUrl(imagePath: string, imageRoot: string, dbImageRoot: string): string {
  const rel = normalize(relative(imageRoot, imagePath)).split(sep).join("/");
  return dbUrlJoin(dbImageRoot, rel);
}

export function defaultOutputName(psdName: string): string {
  return sanitizeAssetName(basename(psdName, extname(psdName)));
}

export function ensurePathInsideAssets(projectPath: string, fsPath: string): string {
  const assetsPath = resolve(projectPath, "assets");
  const resolvedPath = resolve(fsPath);
  const relativePath = relative(assetsPath, resolvedPath);
  if (relativePath.startsWith("..") || relativePath === "" || relativePath.includes(`..${sep}`)) {
    if (resolvedPath !== assetsPath) {
      throw new Error(`Output directory must be inside project assets: ${assetsPath}`);
    }
  }
  return resolvedPath;
}

export function fsPathToAssetsDbUrl(projectPath: string, fsPath: string): string {
  const assetsPath = resolve(projectPath, "assets");
  const resolvedPath = ensurePathInsideAssets(projectPath, fsPath);
  const relativePath = relative(assetsPath, resolvedPath).split(sep).join("/");
  return relativePath ? dbUrlJoin("db://assets", relativePath) : "db://assets";
}
