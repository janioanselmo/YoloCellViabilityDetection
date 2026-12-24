# Executa o notebook inteiro com dados sintéticos e um YOLO de mentira: confere a
# lógica (filtro, divisão, treino, limiar, teste), não o desempenho do modelo.
# Não treina nada. Rodar com: python -m pytest tests
import json
import sys
import types
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import cv2  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402

NOTEBOOK = Path(__file__).resolve().parents[1] / "tcc_yolo_cell_detection.ipynb"
CELULAS = ["".join(c["source"]) for c in json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]]
SEMENTES = [42, 123, 456]


class Tensor(np.ndarray):
    def __getitem__(self, i):
        return tensor(np.asarray(self)[i])

    def cpu(self):
        return self

    def numpy(self):
        return np.asarray(self)


def tensor(x):
    return np.asarray(x, dtype=float).view(Tensor)


class Caixa:
    def __init__(self, xyxy, conf, cls):
        self.xyxy, self.conf, self.cls = tensor(xyxy).reshape(-1, 4), tensor(conf), tensor(cls)

    def __len__(self):
        return len(self.conf)

    def __iter__(self):
        return (Caixa(self.xyxy[i], [self.conf[i]], [self.cls[i]]) for i in range(len(self)))


# Acha todas as células do gabarito menos a primeira de cada imagem (confiança 0,8)
# e inventa uma caixa de confiança 0,3. Limiar ótimo esperado: 0,35.
class YOLOFalso:
    treinos = []
    names = {0: "COM_corante", 1: "SEM_corante"}

    def __init__(self, peso):
        self.model = types.SimpleNamespace(parameters=lambda: [])
        self.args = json.loads(Path(peso).read_text()) if Path(peso).exists() else None

    def train(self, **args):
        YOLOFalso.treinos.append(args)
        pasta = Path(args["project"]) / args["name"]
        (pasta / "weights").mkdir(parents=True, exist_ok=True)
        for nome in ("best.pt", "last.pt"):
            (pasta / "weights" / nome).write_text(json.dumps(args))
        colunas = ["train/box_loss", "val/box_loss", "train/cls_loss", "val/cls_loss", "metrics/mAP50(B)",
                   "metrics/mAP50-95(B)", "metrics/precision(B)", "metrics/recall(B)"]
        pd.DataFrame(np.full((12, 8), 0.5), columns=colunas).to_csv(pasta / "results.csv", index=False)
        cv2.imwrite(str(pasta / "BoxF1_curve.png"), np.zeros((8, 8, 3), np.uint8))
        self.trainer = types.SimpleNamespace(save_dir=pasta)

    def val(self, split="val", **_):
        assert split == "val", "o teste não pode ser usado para escolher"
        mapa = 0.5 + (0.1 if self.args["cls"] == 1.0 else 0) + self.args["seed"] / 1e5
        return types.SimpleNamespace(box=types.SimpleNamespace(map50=mapa, map=mapa / 2))

    def __call__(self, caminho, conf, verbose):
        caminho = Path(caminho)
        altura, largura = cv2.imread(str(caminho)).shape[:2]
        rotulo = caminho.parents[2] / "labels" / caminho.parent.name / f"{caminho.stem}.txt"
        caixas = [[float(v) for v in linha.split()] for linha in rotulo.read_text().splitlines()]
        achadas = [([(x - w / 2) * largura, (y - h / 2) * altura, (x + w / 2) * largura, (y + h / 2) * altura], 0.8, c)
                   for c, x, y, w, h in caixas[1:]] + [([0, 0, 5, 5], 0.3, 0)]
        achadas = [a for a in achadas if a[1] >= conf]
        return [types.SimpleNamespace(boxes=Caixa(*map(list, zip(*achadas))) if achadas else None)]


def imagem(rng, celulas):
    foto = cv2.resize(rng.integers(60, 200, (12, 12), np.uint8), (320, 320), interpolation=cv2.INTER_CUBIC)
    for x, y, w, h in celulas:
        cv2.ellipse(foto, (int(x + w / 2), int(y + h / 2)), (int(w / 2), int(h / 2)), 0, 0, 360, 20, -1)
    return foto


# Células comuns de lados 30 a 39 no treino; validação e teste têm também uma
# minúscula, uma enorme e uma alongada, e uma imagem sem célula nenhuma.
def criar_dataset(raiz):
    rng = np.random.default_rng(0)
    for split, n in [("train", 6), ("valid", 3), ("test", 3)]:
        pasta = raiz / split
        pasta.mkdir(parents=True)
        imagens, anotacoes = [], []
        for i in range(n):
            if split == "train":
                caixas = [[20 + 60 * k, 20 + 40 * i, 30 + k + i, 32 + k] for k in range(4)]
            elif i == n - 1:
                caixas = []
            else:
                caixas = [[10, 10, 32, 33], [80, 10, 6, 6], [120, 60, 180, 180], [10, 250, 150, 12]]
            nome = f"{split}{i}_jpg.rf.{split}{i}.jpg"
            cv2.imwrite(str(pasta / nome), imagem(rng, caixas))
            imagens.append({"id": i, "file_name": nome, "width": 320, "height": 320})
            anotacoes += [{"id": 100 * i + k, "image_id": i, "category_id": k % 2, "bbox": c} for k, c in enumerate(caixas)]
        (pasta / "_annotations.coco.json").write_text(json.dumps({
            "images": imagens, "annotations": anotacoes,
            "categories": [{"id": 0, "name": "blue cell"}, {"id": 1, "name": "normal cell"}]}))


def preparar(monkeypatch, tmp_path):
    criar_dataset(tmp_path / "dados")
    monkeypatch.setenv("YOLO_CELL_DATA_ROOT", str(tmp_path / "dados"))
    monkeypatch.setenv("YOLO_CELL_WORK_ROOT", str(tmp_path / "saida"))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "saida").mkdir()
    torch = types.ModuleType("torch")
    torch.__version__ = "0"
    torch.Tensor = type("Tensor", (), {})  # o scipy novo procura esta classe quando ha um torch carregado
    torch.manual_seed = lambda s: None
    torch.cuda = types.SimpleNamespace(is_available=lambda: False)
    ultralytics = types.ModuleType("ultralytics")
    ultralytics.__version__, ultralytics.YOLO = "8.3.0", YOLOFalso
    sklearn = types.ModuleType("sklearn")
    selecao, metricas = types.ModuleType("sklearn.model_selection"), types.ModuleType("sklearn.metrics")
    selecao.train_test_split = None
    for nome in ("precision_recall_curve", "f1_score", "confusion_matrix", "classification_report", "roc_curve", "auc"):
        setattr(metricas, nome, None)
    for modulo in (torch, ultralytics, sklearn, selecao, metricas):
        monkeypatch.setitem(sys.modules, modulo.__name__, modulo)
    monkeypatch.setattr(plt, "show", lambda *a, **k: plt.close("all"))
    YOLOFalso.treinos = []


def executar(celulas, ns=None):
    ns = {"__name__": "__main__"} if ns is None else ns
    for i, celula in enumerate(celulas):
        exec(compile(celula, f"celula {i}", "exec"), ns)
    return ns


def test_notebook_inteiro(monkeypatch, tmp_path):
    preparar(monkeypatch, tmp_path)
    ns = executar(CELULAS)
    labels = tmp_path / "saida" / "yolo_dataset" / "labels"

    # Filtro: gabarito completo na validação e no teste, inclusive a imagem vazia
    for split in ("valid", "test"):
        assert [len(f.read_text().splitlines()) for f in sorted((labels / split).iterdir())] == [4, 4, 0]
    assert 0 < sum(len(f.read_text().splitlines()) for f in (labels / "train").iterdir()) < 24
    assert ns["filters"]["max_area"] < 41 * 41

    # Treinos: cada estratégia x semente uma vez, mudando só o fator declarado
    assert len(YOLOFalso.treinos) == 15
    base = next(t for t in YOLOFalso.treinos if t["name"] == "baseline_seed42")
    for t in YOLOFalso.treinos:
        estrategia = next(e for e in ns["ESTRATEGIAS"] if ns["pasta_do_treino"](e, t["seed"]).name == t["name"])
        diferentes = {k for k in t if t[k] != base[k]} - {"name", "seed"}
        assert diferentes == set(ns["ESTRATEGIAS"][estrategia]["mudancas"])

    # Escolha pela validação e medida no teste
    selecao = json.loads((tmp_path / "saida/resultados/selecao.json").read_text(encoding="utf-8"))
    assert (selecao["estrategia"], selecao["limiar"]) == ("High Class Weight", 0.35)
    teste = json.loads((tmp_path / "saida/resultados/avaliacao_teste.json").read_text(encoding="utf-8"))
    assert len(teste) == 1 and teste[0]["imagens"] == 3 and teste[0]["pares_repetidos"] == 0
    assert [s["seed"] for s in teste[0]["por_semente"]] == SEMENTES
    geral = teste[0]["por_semente"][0]["overall"]
    assert (geral["tp"], geral["fp"], geral["fn"]) == (6, 0, 2)
    assert ns["amplitude"] == 0

    # Repetir não treina nem mede de novo; anotação alterada invalida a escolha
    executar(CELULAS[4:6] + CELULAS[10:16], ns)
    assert len(YOLOFalso.treinos) == 15
    assert len(json.loads((tmp_path / "saida/resultados/avaliacao_teste.json").read_text(encoding="utf-8"))) == 1
    (labels / "test" / "test2_jpg.rf.test2.txt").write_text("0 0.5 0.5 0.1 0.1\n")
    with pytest.raises(RuntimeError):
        ns["evaluate_on_test"]()


def test_repeticao_entre_divisoes(monkeypatch, tmp_path):
    preparar(monkeypatch, tmp_path)
    dados = tmp_path / "dados"
    original = dados / "train" / "train0_jpg.rf.train0.jpg"
    foto = cv2.imread(str(original), cv2.IMREAD_GRAYSCALE)

    def plantar(split, indice, nome, conteudo):
        coco = json.loads((dados / split / "_annotations.coco.json").read_text())
        coco["images"][indice]["file_name"] = nome
        (dados / split / "_annotations.coco.json").write_text(json.dumps(coco))
        (dados / split / nome).write_bytes(conteudo)

    plantar("valid", 0, "copia.jpg", original.read_bytes())
    girada = cv2.convertScaleAbs(np.ascontiguousarray(np.rot90(foto)[:, ::-1]), alpha=0.8, beta=20)
    plantar("test", 0, "girada.jpg", cv2.imencode(".jpg", girada, [cv2.IMWRITE_JPEG_QUALITY, 60])[1].tobytes())
    plantar("test", 1, "train1_jpg.rf.outra.jpg", cv2.imencode(".jpg", 255 - foto)[1].tobytes())

    df = executar(CELULAS[:3])["split_overlap"]
    achados = {(t, a, b) for t, a, b in zip(df["tipo"], df["imagem_a"], df["imagem_b"])}
    assert achados == {
        ("arquivo idêntico", "train0_jpg.rf.train0.jpg", "copia.jpg"),
        ("aparência semelhante", "train0_jpg.rf.train0.jpg", "girada.jpg"),
        ("aparência semelhante", "copia.jpg", "girada.jpg"),
        ("mesma foto de origem", "train1_jpg.rf.train1.jpg", "train1_jpg.rf.outra.jpg")}


# Nenhum desempenho digitado pode voltar ao notebook.
def test_sem_resultado_digitado():
    texto = "\n".join(CELULAS)
    for proibido in ("test_f1", "validation_map", "BEST_MODEL_METRICS", "THRESHOLD_CURVE_DATA", "Estimado",
                     "% mAP", "91.9", "90.8", "/kaggle/working/"):
        assert proibido not in texto, proibido
