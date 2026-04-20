import { join } from "node:path";

declare const Editor: any;

module.paths.push(join(Editor.App.path, "node_modules"));

export function load(): void {}

export function unload(): void {}

export const methods = {
  async buildLayoutNodeTree(payload: any): Promise<{
    rootNodeUuid?: string;
    parentNodeUuid?: string;
    parentNodeName?: string;
  }> {
    const cc = require("cc");
    const {
      assetManager,
      Button,
      director,
      Node,
      Sprite,
      UITransform,
      Vec3,
    } = cc;

    const scene = director.getScene();
    if (!scene) {
      throw new Error("No active scene. Open or create a scene before importing PSD layout.");
    }

    const root = new Node(payload.rootName);
    const rootTransform = root.addComponent(UITransform);
    rootTransform.setContentSize(payload.canvasSize.width, payload.canvasSize.height);
    rootTransform.setAnchorPoint(0.5, 0.5);
    root.setPosition(new Vec3(0, 0, 0));

    for (const element of payload.elements ?? []) {
      const child = await createElementNode(element, assetManager, {
        Button,
        Node,
        Sprite,
        UITransform,
        Vec3,
      });
      root.addChild(child);
    }

    const parentNode = payload.parentNodeUuid
      ? findNodeByUuid(scene, payload.parentNodeUuid)
      : undefined;
    const parent = parentNode ?? scene;
    parent.addChild(root);
    return {
      rootNodeUuid: root.uuid,
      parentNodeUuid: parentNode?.uuid,
      parentNodeName: parentNode?.name ?? scene.name,
    };
  },
};

async function createElementNode(element: any, assetManager: any, cc: any): Promise<any> {
  const node = new cc.Node(element.name);
  node.active = Boolean(element.visible);
  node.setPosition(new cc.Vec3(element.cocos_position.x, element.cocos_position.y, 0));

  const transform = node.addComponent(cc.UITransform);
  transform.setContentSize(element.cocos_size.width, element.cocos_size.height);
  transform.setAnchorPoint(element.cocos_anchor.x, element.cocos_anchor.y);

  if (element.type === "sprite" || element.type === "button") {
    const sprite = node.addComponent(cc.Sprite);
    if (element.spriteFrameUuid) {
      sprite.spriteFrame = await loadAssetByUuid(assetManager, element.spriteFrameUuid);
    }
  }

  if (element.type === "button") {
    node.addComponent(cc.Button);
  }

  for (const child of element.children ?? []) {
    node.addChild(await createElementNode(child, assetManager, cc));
  }

  return node;
}

function loadAssetByUuid(assetManager: any, uuid: string): Promise<any> {
  return new Promise((resolve, reject) => {
    assetManager.loadAny({ uuid }, (error: Error | null, asset: unknown) => {
      if (error) {
        reject(error);
        return;
      }
      resolve(asset);
    });
  });
}

function findNodeByUuid(root: any, uuid: string): any | undefined {
  if (!uuid) {
    return undefined;
  }
  if (root.uuid === uuid) {
    return root;
  }
  for (const child of root.children ?? []) {
    const found = findNodeByUuid(child, uuid);
    if (found) {
      return found;
    }
  }
  return undefined;
}
