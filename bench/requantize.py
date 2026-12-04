"""Re-quantize a route A ONNX model to int8 with reduce_range=True (v1.2.0 release files).
Default dynamic quantization (u8 activations, s8 weights) can overflow in ONNX Runtime's int16 accumulation on
x86 CPUs without VNNI (AVX2 only, such as the i7-9700 used for every CPU measurement in the paper). On that machine
the default int8 mDistilBERT scores 66.0% (seed 13) and 24.2% (seed 2) on Human-Test instead of 83.6% and 85.0%;
7-bit weights (reduce_range) remove the overflow. MuRIL int8 collapses with either setting.
Usage: python bench/requantize.py MODEL_DIR   (writes MODEL_DIR/model.int8.onnx from MODEL_DIR/model.onnx)"""
import sys
from onnxruntime.quantization import quantize_dynamic, QuantType

d = sys.argv[1]
quantize_dynamic(f"{d}/model.onnx", f"{d}/model.int8.onnx", weight_type=QuantType.QInt8, reduce_range=True)
print("wrote", f"{d}/model.int8.onnx")
