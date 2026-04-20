declare const Editor: any;

const template = `
<section class="wrapper">
  <h2>PSD Tools Importer</h2>
  <ui-prop>
    <ui-label slot="label" value="Package"></ui-label>
    <div slot="content" class="path-row">
      <ui-input id="inputPath" placeholder="/path/to/export.zip or unpacked directory"></ui-input>
      <ui-button id="browseZipButton">ZIP</ui-button>
      <ui-button id="browseFolderButton">Dir</ui-button>
    </div>
  </ui-prop>
  <ui-prop>
    <ui-label slot="label" value="Output Dir"></ui-label>
    <div slot="content" class="path-row">
      <ui-input id="outputBasePath" placeholder="<project>/assets/psd_generated"></ui-input>
      <ui-button id="browseOutputButton">Browse</ui-button>
    </div>
  </ui-prop>
  <ui-prop>
    <ui-label slot="label" value="Output Name"></ui-label>
    <ui-input slot="content" id="outputName" placeholder="Optional"></ui-input>
  </ui-prop>
  <ui-prop>
    <ui-label slot="label" value="Scene Nodes"></ui-label>
    <ui-checkbox slot="content" id="createSceneNodes" checked></ui-checkbox>
  </ui-prop>
  <ui-prop>
    <ui-label slot="label" value="Selected Parent"></ui-label>
    <ui-checkbox slot="content" id="insertIntoSelectedNode" checked></ui-checkbox>
  </ui-prop>
  <div class="actions">
    <ui-button id="importButton">Import Package</ui-button>
  </div>
  <pre id="log"></pre>
</section>
`;

const style = `
.wrapper {
  padding: 12px;
  color: var(--color-normal-contrast);
}
h2 {
  margin: 0 0 12px;
  font-size: 16px;
}
.actions {
  margin-top: 16px;
}
.path-row {
  display: flex;
  gap: 6px;
  width: 100%;
}
.path-row ui-input {
  flex: 1;
}
#log {
  margin-top: 16px;
  min-height: 120px;
  white-space: pre-wrap;
  color: var(--color-normal-contrast);
}
`;

export const $ = {
  inputPath: "#inputPath",
  outputBasePath: "#outputBasePath",
  browseZipButton: "#browseZipButton",
  browseFolderButton: "#browseFolderButton",
  browseOutputButton: "#browseOutputButton",
  outputName: "#outputName",
  createSceneNodes: "#createSceneNodes",
  insertIntoSelectedNode: "#insertIntoSelectedNode",
  importButton: "#importButton",
  log: "#log",
};

export const methods = {
  appendLog(this: any, message: string): void {
    const log = this.$.log as HTMLElement;
    log.textContent = `${log.textContent ?? ""}${message}\n`;
  },
};

export function ready(this: any): void {
  const appendLog = (message: string): void => {
    const log = this.$.log as HTMLElement;
    log.textContent = `${log.textContent ?? ""}${message}\n`;
  };

  const projectPath = Editor.Project?.path ?? "";
  if (projectPath && !this.$.outputBasePath.value) {
    this.$.outputBasePath.value = `${projectPath}/assets/psd_generated`;
  }

  this.$.browseZipButton.addEventListener("confirm", async () => {
    const result = await Editor.Dialog.select({
      title: "Select PSD Tools Export Zip",
      path: projectPath,
      type: "file",
      filters: [{ name: "PSD Tools Export", extensions: ["zip"] }],
    });
    if (!result.canceled && result.filePaths?.[0]) {
      this.$.inputPath.value = result.filePaths[0];
    }
  });

  this.$.browseFolderButton.addEventListener("confirm", async () => {
    const result = await Editor.Dialog.select({
      title: "Select Unpacked PSD Tools Export Directory",
      path: projectPath,
      type: "directory",
    });
    if (!result.canceled && result.filePaths?.[0]) {
      this.$.inputPath.value = result.filePaths[0];
    }
  });

  this.$.browseOutputButton.addEventListener("confirm", async () => {
    const result = await Editor.Dialog.select({
      title: "Select Output Directory Under Project Assets",
      path: `${projectPath}/assets`,
      type: "directory",
    });
    if (!result.canceled && result.filePaths?.[0]) {
      this.$.outputBasePath.value = result.filePaths[0];
    }
  });

  this.$.importButton.addEventListener("confirm", async () => {
    const inputPath = this.$.inputPath.value.trim();
    const outputBasePath = this.$.outputBasePath.value.trim();
    const outputName = this.$.outputName.value.trim();
    const createSceneNodes = Boolean(this.$.createSceneNodes.value);
    const insertIntoSelectedNode = Boolean(this.$.insertIntoSelectedNode.value);
    if (!inputPath) {
      appendLog("Please input an export.zip path or an unpacked package directory.");
      return;
    }

    appendLog(`Importing ${inputPath}...`);
    try {
      const result = await Editor.Message.request("psd-tools-importer", "import-package", {
        inputPath,
        outputName: outputName || undefined,
        outputBasePath: outputBasePath || undefined,
        createSceneNodes,
        insertIntoSelectedNode,
      });
      appendLog(JSON.stringify(result, null, 2));
    } catch (error) {
      appendLog(error instanceof Error ? error.message : String(error));
    }
  });
}

export function close(): void {}

export { style, template };
