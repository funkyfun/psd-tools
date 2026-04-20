import assert from "node:assert/strict";
import { test } from "node:test";

import { countElements, validateLayout } from "../source/shared/layout";
import { findSpriteFrameUuid } from "../source/asset-resolver";
import { buildScenePayload } from "../source/prefab-builder";
import { ensurePathInsideAssets, fsPathToAssetsDbUrl } from "../source/shared/fs-utils";
import type { CocosLayout } from "../source/shared/types";

const layout: CocosLayout = {
  metadata: {
    psd_name: "design.psd",
    canvas_size: { width: 100, height: 80 },
  },
  elements: [
    {
      id: "panel",
      name: "panel",
      type: "node",
      visible: true,
      cocos_position: { x: 0, y: 0 },
      cocos_size: { width: 100, height: 80 },
      cocos_anchor: { x: 0.5, y: 0.5 },
      children: [
        {
          id: "icon",
          name: "icon",
          type: "sprite",
          visible: true,
          cocos_position: { x: 10, y: 5 },
          cocos_size: { width: 20, height: 20 },
          cocos_anchor: { x: 0.5, y: 0.5 },
          image_file: "images/icon.png",
        },
      ],
    },
  ],
};

test("validateLayout accepts recursive Cocos layout", () => {
  validateLayout(layout);
  assert.equal(countElements(layout.elements), 2);
});

test("buildScenePayload attaches SpriteFrame UUIDs", () => {
  const payload = buildScenePayload("design_root", layout.metadata.canvas_size, layout.elements, [
    { imageFile: "images/icon.png", spriteFrameUuid: "sprite-frame-uuid" },
  ], "parent-node-uuid");

  assert.equal(payload.parentNodeUuid, "parent-node-uuid");
  assert.equal(payload.elements[0].children?.[0].spriteFrameUuid, "sprite-frame-uuid");
});

test("findSpriteFrameUuid searches nested sub assets", () => {
  assert.equal(
    findSpriteFrameUuid({
      uuid: "texture",
      type: "cc.Texture2D",
      subAssets: {
        spriteFrame: {
          uuid: "sprite-frame",
          type: "cc.SpriteFrame",
        },
      },
    }),
    "sprite-frame",
  );
});

test("fsPathToAssetsDbUrl converts selected output directory to db url", () => {
  assert.equal(
    fsPathToAssetsDbUrl("/project", "/project/assets/ui/generated"),
    "db://assets/ui/generated",
  );
});

test("ensurePathInsideAssets rejects output directories outside assets", () => {
  assert.throws(() => ensurePathInsideAssets("/project", "/project/extensions"));
});
