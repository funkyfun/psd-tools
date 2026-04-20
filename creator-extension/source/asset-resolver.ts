import type { AssetInfo, CocosElement, SpriteFrameBinding } from "./shared/types";
import type { EditorAdapter } from "./adapters/editor-adapter";

export async function resolveSpriteFrames(
  elements: CocosElement[],
  imageDbUrls: Map<string, string>,
  editor: EditorAdapter,
): Promise<SpriteFrameBinding[]> {
  const bindings: SpriteFrameBinding[] = [];

  for (const imageFile of collectImageFiles(elements)) {
    const dbUrl = imageDbUrls.get(imageFile);
    if (!dbUrl) {
      throw new Error(`Image file is missing from imported package: ${imageFile}`);
    }
    const info = await editor.queryAssetInfo(dbUrl);
    const spriteFrameUuid = findSpriteFrameUuid(info);
    if (!spriteFrameUuid) {
      throw new Error(`Cannot resolve SpriteFrame for ${dbUrl}. Try refreshing AssetDB.`);
    }
    bindings.push({ imageFile, spriteFrameUuid });
  }

  return bindings;
}

export function findSpriteFrameUuid(info: AssetInfo | null): string | undefined {
  if (!info) {
    return undefined;
  }
  if (info.type === "cc.SpriteFrame" || info.importer === "sprite-frame") {
    return info.uuid;
  }
  for (const subAsset of Object.values(info.subAssets ?? {})) {
    const uuid = findSpriteFrameUuid(subAsset);
    if (uuid) {
      return uuid;
    }
  }
  return undefined;
}

function collectImageFiles(elements: CocosElement[]): string[] {
  const result: string[] = [];
  for (const element of elements) {
    if (element.image_file) {
      result.push(element.image_file);
    }
    result.push(...collectImageFiles(element.children ?? []));
  }
  return result;
}
