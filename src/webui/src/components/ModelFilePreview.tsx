import { useEffect, useRef, useState } from "react";
import { Alert, Button, Spin } from "antd";
import {
  Box3, Color, DirectionalLight, Group, HemisphereLight, LoadingManager, Material, Mesh,
  MeshStandardMaterial, PerspectiveCamera, Scene, Texture, Vector3, WebGLRenderer,
  type BufferGeometry, type Object3D,
} from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OBJLoader } from "three/addons/loaders/OBJLoader.js";
import { STLLoader } from "three/addons/loaders/STLLoader.js";
import type { ApiClient } from "../api/client";
import type { TranslateFn } from "../types";
import { fileExtension, type PreviewFile } from "../utils/filePreview";
import { ExternalModelResources, localGltfSource } from "../utils/modelPreview";

async function readModel(source: ArrayBuffer, ext: string): Promise<Object3D> {
  if (ext === "stl") {
    const geometry = new STLLoader().parse(source);
    return new Mesh(geometry, new MeshStandardMaterial({ color: 0x78abbc, roughness: 0.58 }));
  }
  if (ext === "obj") return new OBJLoader().parse(new TextDecoder().decode(source));

  const gltf = localGltfSource(source, ext === "glb");
  const manager = new LoadingManager();
  // GLTFLoader may create blob URLs for textures stored inside the same file.
  manager.setURLModifier((url) => {
    if (url.startsWith("blob:") || url.startsWith("data:")) return url;
    throw new ExternalModelResources();
  });
  return (await new GLTFLoader(manager).parseAsync(gltf, "")).scene;
}

function disposeModel(model: Object3D): void {
  const geometries = new Set<BufferGeometry>();
  const materials = new Set<Material>();
  const textures = new Set<Texture>();
  model.traverse((node) => {
    const { geometry, material } = node as Mesh;
    if (geometry) geometries.add(geometry);
    for (const entry of Array.isArray(material) ? material : material ? [material] : []) materials.add(entry);
  });
  for (const material of materials) {
    for (const value of Object.values(material)) if (value instanceof Texture) textures.add(value);
    material.dispose();
  }
  for (const texture of textures) {
    texture.dispose();
    const image = texture.source.data;
    if (typeof ImageBitmap !== "undefined" && image instanceof ImageBitmap) image.close();
  }
  for (const geometry of geometries) geometry.dispose();
}

function modelViewer(container: HTMLDivElement, model: Object3D, upZ: boolean, name: string) {
  const bounds = new Box3().setFromObject(model);
  const center = bounds.getCenter(new Vector3());
  const size = bounds.getSize(new Vector3());
  const max = Math.max(size.x, size.y, size.z);
  if (bounds.isEmpty() || !Number.isFinite(max) || max <= 0) throw new Error("Invalid model bounds");

  const pivot = new Group();
  pivot.add(model);
  pivot.scale.setScalar(1 / max);
  pivot.position.copy(center).multiplyScalar(-1 / max);
  const scene = new Scene();
  scene.background = new Color(0x111b22);
  const key = new DirectionalLight(0xffffff, 2.6);
  key.position.set(2, 4, 3);
  scene.add(pivot, new HemisphereLight(0xffffff, 0x38495c, 2), key);

  const camera = new PerspectiveCamera(45, 1, 0.001, 100);
  if (upZ) camera.up.set(0, 0, 1);
  const renderer = new WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.domElement.setAttribute("aria-label", name);
  renderer.domElement.tabIndex = 0;
  container.replaceChildren(renderer.domElement);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.minDistance = 0.08;
  controls.maxDistance = 20;
  controls.listenToKeyEvents(renderer.domElement);
  const draw = () => renderer.render(scene, camera);
  controls.addEventListener("change", draw);

  const reset = () => {
    const distance = 2.8 / Math.min(camera.aspect, 1);
    const direction = upZ ? new Vector3(1, -1, 0.8) : new Vector3(1, 0.8, 1);
    camera.position.copy(direction.normalize().multiplyScalar(Math.min(distance, controls.maxDistance)));
    controls.target.set(0, 0, 0);
    controls.update();
    draw();
  };
  const resize = () => {
    const width = Math.max(container.clientWidth, 1);
    const height = Math.max(container.clientHeight, 1);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height, false);
    draw();
  };
  const observer = new ResizeObserver(resize);
  observer.observe(container);
  resize();
  reset();
  return {
    reset,
    dispose() {
      observer.disconnect();
      controls.dispose();
      renderer.dispose();
      renderer.forceContextLoss();
      renderer.domElement.remove();
    },
  };
}

export default function ModelFilePreview({ file, api, userId, tr }: {
  file: PreviewFile; api: ApiClient; userId: string; tr: TranslateFn;
}): JSX.Element {
  const { filename, path, docId } = file;
  const container = useRef<HTMLDivElement>(null);
  const viewer = useRef<ReturnType<typeof modelViewer>>();
  const [state, setState] = useState<"loading" | "ready" | "failed" | "external">("loading");

  useEffect(() => {
    const element = container.current;
    if (!element) return;
    const controller = new AbortController();
    const ext = fileExtension(filename);
    let model: Object3D | undefined;
    setState("loading");
    void (async () => {
      try {
        const source = await api.readBinaryPreview(userId, { path, docId }, controller.signal, 32 * 1024 * 1024);
        if (controller.signal.aborted) return;
        const loaded = await readModel(source, ext);
        if (controller.signal.aborted) {
          disposeModel(loaded);
          return;
        }
        model = loaded;
        viewer.current = modelViewer(element, loaded, ext === "stl", filename);
        setState("ready");
      } catch (error) {
        if (!controller.signal.aborted) setState(error instanceof ExternalModelResources ? "external" : "failed");
      }
    })();
    return () => {
      controller.abort();
      viewer.current?.dispose();
      viewer.current = undefined;
      if (model) disposeModel(model);
    };
  }, [api, filename, path, docId, userId]);

  return <div className="file-model-preview">
    {state === "ready" && <div className="file-preview-toolbar">
      <span>{tr("Drag to rotate, scroll to zoom", "拖动旋转，滚轮缩放")}</span>
      <Button size="small" onClick={() => viewer.current?.reset()}>{tr("Reset view", "重置视角")}</Button>
    </div>}
    {state === "loading" && <Spin />}
    {state === "external" && <Alert showIcon type="info"
      message={tr("This glTF uses external resources. Preview supports self-contained glTF or GLB.", "此 glTF 引用了外部资源，预览支持自包含 glTF 或 GLB。")} />}
    {state === "failed" && <Alert showIcon type="error"
      message={tr("Unable to load the model. You can download the original file.", "暂时无法显示模型，可下载原文件。")} />}
    <div ref={container} className="file-model-canvas" hidden={state === "external" || state === "failed"} />
  </div>;
}
