# Grupo 3 · Integração das dicas

Use Python 3.11 ou superior. Mantenha os arquivos deste pacote no servidor, na mesma pasta. O banco `questoes.db` contém as 50 questões e a dica de cada uma na coluna `questoes.dica`.

Configure `SUPABASE_URL` e `SUPABASE_SECRET_KEY` como variáveis de ambiente do servidor, usando o `env` já fornecido pela turma. O módulo lê as variáveis do processo. Mantenha a chave e o banco SQLite no servidor.

## Fluxo no servidor

1. Importe `buscar_questao` de `api_questoes.py` e chame `buscar_questao(numero)` com o número da questão atual. O retorno contém `id`, `numero`, `enunciado`, `pontuacao` e `dificuldade`. O `id` usa o número da questão. A pontuação vem como `None` em Python e `null` em JSON até a turma definir esse campo. `None` como retorno da função indica que a questão não existe. `ErroConsultaSupabase` indica falha de consulta.
2. Para ler a dica do SQLite, abra `questoes.db` com `sqlite3` e chame `ModuloDicas(banco).iniciar_tentativa(questao["numero"])`. A conexão SQLite pode ser fechada depois que a pilha estiver carregada.
3. Guarde a tentativa no servidor para aquele aluno. No clique em **Me dê uma dica**, chame `tentativa.revelar_proxima_dica()` e envie o texto à tela. A pilha guarda até uma dica. Quando a pilha esvazia, o método devolve `None`.

## Ler as dicas do Supabase

Depois que um administrador executar `dicas-supabase-uma-por-questao.sql` no projeto da turma, a etapa 2 pode usar `iniciar_tentativa_supabase(questao["numero"])` de `dicas.py`. Ela busca a coluna `dica` pelo número e monta a mesma pilha. A consulta de questões continua retornando os dados que o jogo precisa para exibir a pergunta.
