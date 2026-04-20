export type CocosElementType = "node" | "sprite" | "button";

export interface CocosLayout {
  metadata: {
    psd_name: string;
    canvas_size: {
      width: number;
      height: number;
    };
    generated_at?: string;
    version?: string;
  };
  elements: CocosElement[];
}

export interface CocosElement {
  id: string;
  name: string;
  type: CocosElementType;
  visible: boolean;
  cocos_position: {
    x: number;
    y: number;
  };
  cocos_size: {
    width: number;
    height: number;
  };
  cocos_anchor: {
    x: number;
    y: number;
  };
  image_file?: string;
  children?: CocosElement[];
}

export interface ImportPackageOptions {
  inputPath: string;
  outputName?: string;
  outputBasePath?: string;
  createSceneNodes?: boolean;
  insertIntoSelectedNode?: boolean;
  parentNodeUuid?: string;
}

export interface ImportedPackage {
  name: string;
  dbRootUrl: string;
  fsRootPath: string;
  layout: CocosLayout;
  imageDbUrls: Map<string, string>;
}

export interface SpriteFrameBinding {
  imageFile: string;
  spriteFrameUuid: string;
}

export interface SceneBuildElement extends CocosElement {
  spriteFrameUuid?: string;
  children?: SceneBuildElement[];
}

export interface SceneBuildPayload {
  rootName: string;
  parentNodeUuid?: string;
  canvasSize: {
    width: number;
    height: number;
  };
  elements: SceneBuildElement[];
}

export interface ImportPackageResult {
  name: string;
  dbRootUrl: string;
  fsRootPath: string;
  rootNodeUuid?: string;
  parentNodeUuid?: string;
  parentNodeName?: string;
  nodeCount: number;
  imageCount: number;
  warnings: string[];
}

export interface AssetInfo {
  name?: string;
  displayName?: string;
  source?: string;
  path?: string;
  url?: string;
  file?: string;
  uuid?: string;
  importer?: string;
  type?: string;
  isDirectory?: boolean;
  subAssets?: Record<string, AssetInfo>;
}
