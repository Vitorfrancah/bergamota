# Bergamota finanças

Controle financeiro de casal. Site estático (Vercel) com login Google e dados no Firebase.

- `index.html`: o app.
- `config.js`: configuração pública do Firebase e emails liberados.
- `firestore.rules`: regras do banco (colar em Firestore Database > Regras).
- `?demo` no endereço abre a demonstração com dados fictícios, salvos só no navegador.

## QA e produção

- **QA:** `qa/index.html` é o app que roda dentro do Claude (artifact), com dados próprios de teste.
- **Produção:** `index.html` é gerado a partir do QA com `python3 tools/build.py`, que troca o banco do Claude pelo Firebase e põe o login e a demonstração.
- Fluxo: melhorar e testar no QA, e só quando aprovado rodar o build e enviar para o GitHub. O Vercel atualiza sozinho.
- `qa/` e `tools/` não vão para o site (ver `.vercelignore`).
