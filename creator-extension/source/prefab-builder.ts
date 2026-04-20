import type {
  CocosElement,
  SceneBuildElement,
  SceneBuildPayload,
  SpriteFrameBinding,
} from "./shared/types";

export function buildScenePayload(
  rootName: string,
  canvasSize: { width: number; height: number },
  elements: CocosElement[],
  spriteFrameBindings: SpriteFrameBinding[],
  parentNodeUuid?: string,
): SceneBuildPayload {
  const spriteFrameByImage = new Map(
    spriteFrameBindings.map((binding) => [binding.imageFile, binding.spriteFrameUuid]),
  );

  return {
    rootName,
    parentNodeUuid,
    canvasSize,
    elements: elements.map((element) => attachSpriteFrames(element, spriteFrameByImage)),
  };
}

function attachSpriteFrames(
  element: CocosElement,
  spriteFrameByImage: Map<string, string>,
): SceneBuildElement {
  const next: SceneBuildElement = {
    ...element,
    children: element.children?.map((child) => attachSpriteFrames(child, spriteFrameByImage)),
  };
  if (element.image_file) {
    next.spriteFrameUuid = spriteFrameByImage.get(element.image_file);
  }
  return next;
}
