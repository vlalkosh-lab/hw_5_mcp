# Отчёт по ДЗ 5

Я нарешал на **10**.

## 4. Готовый инструмент на localhost

Сначала запустил сервер из шаблона, где был только `ping`. Использовал Python 3.14 и зависимости из [requirements.txt](starter/requirements.txt). Команду выполнил в папке `starter`.

```powershell
python server.py --host 127.0.0.1 --port 8000
```

Запросы отправлял из PowerShell 7. Чтобы JSON было проще читать, в ответах добавил отступы и переносы строк.

### initialize

```powershell
curl.exe -sS http://127.0.0.1:8000/mcp `
    -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" `
    -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"curl","version":"8.23.0"}}}'
```

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "capabilities": {
      "prompts": {"listChanged":false},
      "resources": {"listChanged":false,"subscribe":false},
      "tools": {"listChanged":false}
    },
    "protocolVersion": "2025-11-25",
    "serverInfo": {"name":"Клубное расписание","version":"0.1.0"}
  }
}
```

Сервер вернул `2025-11-25`. Дальше передавал эту версию в заголовке `MCP-Protocol-Version`.

### notifications/initialized

```powershell
curl.exe -sS -i http://127.0.0.1:8000/mcp `
    -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" `
    -H "MCP-Protocol-Version: 2025-11-25" `
    -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'
```

```http
HTTP/1.1 202 Accepted
date: Sat, 19 Dec 2026 21:49:45 GMT
server: uvicorn
content-type: application/json
content-length: 0
```

Уведомление отправил без `id`. С флагом `-i` видно, что сервер принял его и вернул 202 с пустым телом.

### tools/list

```powershell
curl.exe -sS http://127.0.0.1:8000/mcp `
    -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" `
    -H "MCP-Protocol-Version: 2025-11-25" `
    -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {"properties":{},"type":"object","title":"pingArguments"},
        "name": "ping",
        "outputSchema": {
          "properties": {"result":{"title":"Result","type":"string"}},
          "required": ["result"],
          "type": "object",
          "title": "pingOutput"
        }
      }
    ]
  }
}
```

В `inputSchema` у `ping` пустой объект `properties` и нет `required`, поэтому в `arguments` передал `{}`.

### tools/call

```powershell
curl.exe -sS http://127.0.0.1:8000/mcp `
    -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" `
    -H "MCP-Protocol-Version: 2025-11-25" `
    -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"ping","arguments":{}}}'
```

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [{"text":"pong","type":"text"}],
    "isError": false,
    "structuredContent": {"result":"pong"}
  }
}
```

## 6. Поиск аудитории на localhost

В [tools.py](starter/tools.py) перебираю клубы из [расписания](starter/schedule.json) и при точном совпадении `club_id` возвращаю `room`. Строку `Клуб не найден` возвращаю после цикла. Иначе при поиске `rook` функция остановилась бы на первом же клубе `orbit`.

### Тесты

```powershell
python -m unittest discover -s tests -v
```

```text
test_all_clubs (test_lookup.LookupTests.test_all_clubs) ... ok
test_lookup_is_case_sensitive (test_lookup.LookupTests.test_lookup_is_case_sensitive) ... ok
test_unknown_club (test_lookup.LookupTests.test_unknown_club) ... ok
test_ping (test_ping.PingTests.test_ping) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.000s

OK
```

### tools/list

Тесты вызывают функцию напрямую и пройдут, даже если забыть зарегистрировать её на сервере. В [server.py](starter/server.py) рядом с `ping` добавил `mcp.tool()(lookup_club_room)`. Чтобы проверить регистрацию, перезапустил сервер и повторил первые три запроса.

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {"properties":{},"type":"object","title":"pingArguments"},
        "name": "ping",
        "outputSchema": {
          "properties": {"result":{"title":"Result","type":"string"}},
          "required": ["result"],
          "type": "object",
          "title": "pingOutput"
        }
      },
      {
        "description": "Найти аудиторию клуба по точному идентификатору",
        "inputSchema": {
          "properties": {"club_id":{"title":"Club Id","type":"string"}},
          "required": ["club_id"],
          "type": "object",
          "title": "lookup_club_roomArguments"
        },
        "name": "lookup_club_room",
        "outputSchema": {
          "properties": {"result":{"title":"Result","type":"string"}},
          "required": ["result"],
          "type": "object",
          "title": "lookup_club_roomOutput"
        }
      }
    ]
  }
}
```

### Поиск по `orbit` и `ORBIT`

У `lookup_club_room` в `inputSchema` один обязательный аргумент `club_id` типа `string`. Сначала передал `orbit`, потом тот же идентификатор заглавными буквами.

```powershell
curl.exe -sS http://127.0.0.1:8000/mcp `
    -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" `
    -H "MCP-Protocol-Version: 2025-11-25" `
    -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'
```

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "content": [{"text":"Б-204","type":"text"}],
    "isError": false,
    "structuredContent": {"result":"Б-204"}
  }
}
```

```powershell
curl.exe -sS http://127.0.0.1:8000/mcp `
    -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" `
    -H "MCP-Protocol-Version: 2025-11-25" `
    -d '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"ORBIT"}}}'
```

```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "result": {
    "content": [{"text":"Клуб не найден","type":"text"}],
    "isError": false,
    "structuredContent": {"result":"Клуб не найден"}
  }
}
```

Для `ORBIT` значение `isError` тоже равно `false`. Функция просто вернула строку `Клуб не найден`.

## 8. Docker на своём ПК

Выбрал [вариант со своим ПК](https://github.com/Nikfilk2030/missing_semester_hse_cs/tree/main/2026/amcs/year_1/hw_5). В Ubuntu под WSL 2 перешёл в папку `starter`, собрал образ по [Dockerfile](starter/Dockerfile) и запустил контейнер.

```bash
docker build --network=host -t clubs .
docker run -d --rm --name clubs -p 127.0.0.1:8000:8000 clubs
```

`--network=host` понадобился при сборке для скачивания пакетов через сеть WSL. В контейнере сервер слушает `0.0.0.0:8000`, а на ПК порт доступен только по `127.0.0.1:8000`.

Ниже фрагмент одного сеанса. Между `docker ps` и `tools/list` ещё раз выполнил `initialize` и `notifications/initialized`. Эти два запроса в отчёте опустил.

```console
$ docker ps
CONTAINER ID   IMAGE     COMMAND                  CREATED        STATUS                  PORTS                      NAMES
826d0a91afb0   clubs     "python server.py --…"   1 second ago   Up Less than a second   127.0.0.1:8000->8000/tcp   clubs

$ curl -sS http://127.0.0.1:8000/mcp \
    -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
    -H "MCP-Protocol-Version: 2025-11-25" \
    -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {"properties":{},"type":"object","title":"pingArguments"},
        "name": "ping",
        "outputSchema": {
          "properties": {"result":{"title":"Result","type":"string"}},
          "required": ["result"],
          "type": "object",
          "title": "pingOutput"
        }
      },
      {
        "description": "Найти аудиторию клуба по точному идентификатору",
        "inputSchema": {
          "properties": {"club_id":{"title":"Club Id","type":"string"}},
          "required": ["club_id"],
          "type": "object",
          "title": "lookup_club_roomArguments"
        },
        "name": "lookup_club_room",
        "outputSchema": {
          "properties": {"result":{"title":"Result","type":"string"}},
          "required": ["result"],
          "type": "object",
          "title": "lookup_club_roomOutput"
        }
      }
    ]
  }
}

$ curl -sS http://127.0.0.1:8000/mcp \
    -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
    -H "MCP-Protocol-Version: 2025-11-25" \
    -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "content": [{"text":"Б-204","type":"text"}],
    "isError": false,
    "structuredContent": {"result":"Б-204"}
  }
}
```

## 10. Вопрос ассистенту

В LM Studio запустил `openai/gpt-oss-20b` под именем `hw5-clubs`. К серверу в контейнере подключился из Python через `mcp.Client` по адресу `http://127.0.0.1:8000/mcp`.

Вместе с вопросом скрипт отправил модели описания обоих инструментов из `tools/list`. Имя функции и аргументы выбрала сама модель. Скрипт вызвал функцию через `client.call_tool` и передал результат обратно в LM Studio.

**Вопрос**

> Где встречается клуб с идентификатором orbit?

**Вызов инструмента**

```json
{
  "type": "function",
  "id": "33uPRiljxDVygHLrbcvtbJQFZvRFf7Qy",
  "function": {"name":"lookup_club_room","arguments":"{\"club_id\":\"orbit\"}"}
}
```

**Результат**

```json
{
  "_meta": {"io.modelcontextprotocol/serverInfo":{"name":"Клубное расписание","version":"0.1.0"}},
  "content": [{"type":"text","text":"Б-204"}],
  "structuredContent": {"result":"Б-204"},
  "isError": false,
  "resultType": "complete"
}
```

**Ответ ассистента**

> Клуб с идентификатором **orbit** встречается в аудитории **Б‑204**.

### Как повторить

Для повторной проверки добавил [demo.py](starter/demo.py). Он выводит в терминал вызов, результат и ответ модели.

Нужны запущенный контейнер из пункта 8 и локальный сервер LM Studio на порту `1234`. Если модель загружена под другим именем, его нужно указать в `MODEL`. Скрипт запускается из папки `starter` в том же окружении, что и тесты. Вопрос вводится с клавиатуры.

```powershell
python demo.py
```
