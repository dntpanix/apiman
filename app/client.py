# === file: client.py ===
import threading
from typing import Callable
from .models import RequestData, ResponseData
# За бажанням можна переключитися на httpx для async-запитів
import requests

class HttpClient:
    def __init__(self, timeout: int = 15):
        self.timeout = timeout

    def send(self, request: RequestData) -> ResponseData:
        """
        Синхронне виконання HTTP-запиту. Повертає ResponseData.
        Тут можна додати логіку авторизації, обробки файлів, ретраїв тощо.
        """
        try:
            resp = requests.request(
                method=request.method,
                url=request.url,
                params=request.params if request.params else None,
                headers=request.headers if request.headers else None,
                data=request.body.encode('utf-8') if request.body else None,
                timeout=self.timeout
            )

            return ResponseData(
                status_code=resp.status_code,
                headers=dict(resp.headers),
                body=resp.text,
                error=None
            )
        except Exception as e:
            return ResponseData(error=str(e))

    def send_async(self, request: RequestData, callback: Callable[[ResponseData], None]) -> None:
        """
        Виконує send в окремому потоці та викликає callback у цьому ж потоці.
        UI повинен бути готовий отримати результат (через події або queue).
        """
        def target():
            result = self.send(request)
            try:
                callback(result)
            except Exception:
                # callback має бути стійким; тут логувати/ігнорувати помилки
                pass

        thread = threading.Thread(target=target, daemon=True)
        thread.start()