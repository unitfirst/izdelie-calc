// Сжатие фото заказа в отдельном потоке, чтобы интерфейс не замирал.
// Движок — MozJPEG (WASM из Squoosh через @jsquash/jpeg 1.6.0, лежит в lib/mozjpeg): при том же качестве
// файл меньше встроенного JPEG браузера. Получает пиксели уже нужного размера, пробует качества по очереди,
// пока файл не уложится в бюджет, и возвращает первый подходящий (или последний, если не уложился).
import encode from "./lib/mozjpeg/encode.js";

self.onmessage = async e => {
  const { w, h, buf, qs, max } = e.data;
  try {
    const img = { data: new Uint8ClampedArray(buf), width: w, height: h };
    let out = null, q = 0;
    for (q of qs) {
      out = await encode(img, { quality: q });
      if (out.byteLength <= max) break;
    }
    self.postMessage({ ok: true, buf: out, q }, [out]);
  } catch (err) {
    self.postMessage({ ok: false, error: String((err && err.message) || err) });
  }
};
