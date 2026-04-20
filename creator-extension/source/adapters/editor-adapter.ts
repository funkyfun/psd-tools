import { join } from "node:path";

import type { AssetInfo } from "../shared/types";

declare const Editor: any;

export interface EditorAdapter {
  getProjectPath(): string;
  refreshAsset(urlOrUuid: string): Promise<void>;
  queryAssetInfo(urlOrUuidOrPath: string): Promise<AssetInfo | null>;
  executeSceneScript<T = unknown>(method: string, args: unknown[]): Promise<T>;
  getLastSelectedNodeUuid(): string | undefined;
  log(message: string): void;
  warn(message: string): void;
  error(message: string): void;
  openPanel(name: string): Promise<void>;
}

export const PACKAGE_NAME = "psd-tools-importer";

export class CocosEditorAdapter implements EditorAdapter {
  getProjectPath(): string {
    const projectPath = Editor?.Project?.path;
    if (!projectPath) {
      throw new Error("Cannot resolve Cocos project path from Editor.Project.path.");
    }
    return projectPath;
  }

  async refreshAsset(urlOrUuid: string): Promise<void> {
    if (Editor?.Message?.request) {
      await Editor.Message.request("asset-db", "refresh-asset", urlOrUuid);
      return;
    }
    if (Editor?.assetdb?.refresh) {
      await new Promise<void>((resolve, reject) => {
        Editor.assetdb.refresh(urlOrUuid, (err: Error | null) => (err ? reject(err) : resolve()));
      });
      return;
    }
    throw new Error("AssetDB refresh API is unavailable.");
  }

  async queryAssetInfo(urlOrUuidOrPath: string): Promise<AssetInfo | null> {
    if (Editor?.Message?.request) {
      return (await Editor.Message.request(
        "asset-db",
        "query-asset-info",
        urlOrUuidOrPath,
      )) as AssetInfo | null;
    }
    if (Editor?.assetdb?.queryInfoByUrl) {
      return await new Promise<AssetInfo | null>((resolve, reject) => {
        Editor.assetdb.queryInfoByUrl(urlOrUuidOrPath, (err: Error | null, info: AssetInfo) => {
          if (err) {
            reject(err);
            return;
          }
          resolve(info ?? null);
        });
      });
    }
    return null;
  }

  async executeSceneScript<T = unknown>(method: string, args: unknown[]): Promise<T> {
    return (await Editor.Message.request("scene", "execute-scene-script", {
      name: PACKAGE_NAME,
      method,
      args,
    })) as T;
  }

  getLastSelectedNodeUuid(): string | undefined {
    return Editor?.Selection?.getLastSelected?.("node") || undefined;
  }

  log(message: string): void {
    Editor?.log?.(`[PSD Tools] ${message}`) ?? console.log(`[PSD Tools] ${message}`);
  }

  warn(message: string): void {
    Editor?.warn?.(`[PSD Tools] ${message}`) ?? console.warn(`[PSD Tools] ${message}`);
  }

  error(message: string): void {
    Editor?.error?.(`[PSD Tools] ${message}`) ?? console.error(`[PSD Tools] ${message}`);
  }

  async openPanel(name: string): Promise<void> {
    await Editor.Panel.open(`${PACKAGE_NAME}.${name}`);
  }
}

export function projectAssetPath(projectPath: string, dbUrl: string): string {
  const relativePath = dbUrl.replace(/^db:\/\/assets\/?/, "");
  return join(projectPath, "assets", relativePath);
}
