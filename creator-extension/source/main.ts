import { CocosEditorAdapter } from "./adapters/editor-adapter";
import { importLayoutPackage } from "./importer";
import type { ImportPackageOptions } from "./shared/types";

const editor = new CocosEditorAdapter();

export function load(): void {
  editor.log("extension loaded");
}

export function unload(): void {
  editor.log("extension unloaded");
}

export const methods = {
  async openPanel(): Promise<void> {
    await editor.openPanel("default");
  },

  async importPackage(options: ImportPackageOptions) {
    try {
      const result = await importLayoutPackage(options, editor);
      editor.log(
        `Imported ${result.name}: ${result.nodeCount} nodes, ${result.imageCount} images.`,
      );
      return result;
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      editor.error(message);
      throw error;
    }
  },
};
