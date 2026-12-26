# Dowody do oddania

- **01** · Zrzut z wynikami git --version, code --version, docker --version
  i docker run hello-world. Temat e-maila zgodnie z kartą instalacji,
  z własnym imieniem, nazwiskiem i grupą. Ustal faktyczny adres odbiorcy.
- **02** · Uzupełnij 02-s3-lambda.md, dołącz zrzuty, wyniki HTTP i link do commita.
- **03** · Block Public Access, działający odczyt 12 rekordów i AccessDenied
  dla obiektu kontrolnego przy tej samej tożsamości. Opisz prefiksy.
- **04** · 201, odczyt 200 z DRAFT, powtórzenie 200, konflikt 409, błędy
  400 i 404. Opcjonalnie skorelowany log.
- **05** · 202, PENDING, COMPLETED i 200 po ponowieniu dla tego samego ID.
  Osobno wynik testu powtórnego dostarczenia.
- **06** · Wygenerowana tabela z rzeczywistych odpowiedzi, wniosek, 12
  powiązanych UUID i log awarii oraz wynik GET dla jednego wspólnego ID.
- **07** · Linki do przebiegów CI i CD, dwa tagi lub digesty ECR oraz
  stare i nowe odpowiedzi HTTP dla tego samego ID.
- **08** · Wersje i decyzja w trzech odpowiedziach po rollout i rollbacku.
  Drugi dowód obejmuje 202, COMPLETED, ponowienie 200, ten sam ID w logach,
  wersję API i link do wdrożenia.

Wklej wyniki dopiero po wykonaniu prób. Do każdego etapu dołącz link do
konkretnego commita. Przed publikacją usuń z dowodów dane dostępowe i
zanonimizuj dane wymagające ochrony zgodnie z wytycznymi kursu.
