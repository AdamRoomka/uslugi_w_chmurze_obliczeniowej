# Lab 04 · HTTP API i DynamoDB

Wdrożenie AWS SAM w regionie eu-north-1, `Stage=draft`. Trasy były
podpisywane przez klienta SigV4. Poniżej fragment rzeczywistych prób.

~~~text
POST /requests → 201 {"requestId": "65146452-77ee-416f-8299-280686a6a4e5", "statusUrl": "/requests/65146452-77ee-416f-8299-280686a6a4e5"}
GET /requests/65146452-77ee-416f-8299-280686a6a4e5 → 200 {"requestId": "65146452-77ee-416f-8299-280686a6a4e5", "status": "DRAFT", "apiVersion": "1.0.0"}
POST /requests → 200 {"requestId": "65146452-77ee-416f-8299-280686a6a4e5", "statusUrl": "/requests/65146452-77ee-416f-8299-280686a6a4e5", "status": "DRAFT", "apiVersion": "1.0.0"}
POST /requests → 409 {"error": "Identyfikator jest już użyty dla innych danych"}
POST /requests → 400 {"error": "Expecting property name enclosed in double quotes: line 1 column 2 (char 1)"}
GET /requests/08755958-d442-4a6c-89ab-c0a83d19361c → 404 {"error": "Brak zlecenia"}
~~~
