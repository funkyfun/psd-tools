import { readFile } from "node:fs/promises";

import type { CocosElement, CocosLayout } from "./types";

export async function readLayoutJson(layoutPath: string): Promise<CocosLayout> {
  const raw = await readFile(layoutPath, "utf8");
  const layout = JSON.parse(raw) as CocosLayout;
  validateLayout(layout);
  return layout;
}

export function validateLayout(layout: CocosLayout): void {
  if (!layout || typeof layout !== "object") {
    throw new Error("cocos_layout.json must contain a JSON object.");
  }
  if (!layout.metadata?.psd_name) {
    throw new Error("cocos_layout.json metadata.psd_name is required.");
  }
  if (!Number.isFinite(layout.metadata.canvas_size?.width)) {
    throw new Error("cocos_layout.json metadata.canvas_size.width is required.");
  }
  if (!Number.isFinite(layout.metadata.canvas_size?.height)) {
    throw new Error("cocos_layout.json metadata.canvas_size.height is required.");
  }
  if (!Array.isArray(layout.elements)) {
    throw new Error("cocos_layout.json elements must be an array.");
  }
  for (const element of layout.elements) {
    validateElement(element);
  }
}

export function countElements(elements: CocosElement[]): number {
  let count = 0;
  for (const element of elements) {
    count += 1;
    count += countElements(element.children ?? []);
  }
  return count;
}

function validateElement(element: CocosElement): void {
  if (!element.name || typeof element.name !== "string") {
    throw new Error("Each layout element must have a string name.");
  }
  if (!["node", "sprite", "button"].includes(element.type)) {
    throw new Error(`Unsupported element type: ${element.type}`);
  }
  assertFinitePoint(element.cocos_position, `element ${element.name}.cocos_position`);
  assertFiniteSize(element.cocos_size, `element ${element.name}.cocos_size`);
  assertFinitePoint(element.cocos_anchor, `element ${element.name}.cocos_anchor`);
  for (const child of element.children ?? []) {
    validateElement(child);
  }
}

function assertFinitePoint(value: { x: number; y: number } | undefined, label: string): void {
  if (!value || !Number.isFinite(value.x) || !Number.isFinite(value.y)) {
    throw new Error(`${label} must contain finite x/y numbers.`);
  }
}

function assertFiniteSize(
  value: { width: number; height: number } | undefined,
  label: string,
): void {
  if (!value || !Number.isFinite(value.width) || !Number.isFinite(value.height)) {
    throw new Error(`${label} must contain finite width/height numbers.`);
  }
}
