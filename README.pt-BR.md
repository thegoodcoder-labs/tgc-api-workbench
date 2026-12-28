# API Workbench

![The Good Coder Labs · API Workbench · Ferramentas de desenvolvimento](docs/cover.svg)

[English](README.md) · Developer Tools · Em desenvolvimento antes da versão 1.0

Teste como seu cliente HTTP trata uma requisição autenticada, uma anônima e outra com credencial expirada simulada. Os dois ambientes usam dados sintéticos. Basta Python 3.11 ou superior e permissão para conexões locais. Não há pacotes para instalar.

## Primeiro teste

Na pasta do projeto, execute o comando abaixo.

```sh
python3 -B workbench.py run --environment environments/local.postman_environment.json
```

O resultado esperado é saída padrão de três linhas, sem mensagens de erro e com código 0.

```text
member 200
anonymous 401
expired 401
```

As duas recusas fazem parte do teste. A API devolve o ambiente e o resultado da autenticação. O servidor encerra ao final. Para testar o segundo ambiente, troque local por sandbox no nome do arquivo.

## Teste no Postman

1. Execute `python3 -B workbench.py serve --environment environments/local.postman_environment.json`.
2. Importe a [coleção](auth.postman_collection.json) e o [ambiente local](environments/local.postman_environment.json) no aplicativo de desktop. Selecione o ambiente e confira se baseUrl corresponde ao endereço local exibido. Execute as três consultas. São nove verificações.
3. Encerre com Ctrl+C. Para trocar de ambiente, repita o processo com [sandbox](environments/sandbox.postman_environment.json) nos dois lados. Remova as cópias importadas ao terminar.

Use GET /local/me na porta 8765 ou GET /sandbox/me na 8766. Outro ambiente retorna 404. Se a porta estiver ocupada, o comando termina com código 1. Encerre a instância anterior que você iniciou ou use o outro ambiente. Nunca insira credenciais reais. A API compara rótulos sintéticos fixos. Não emite tokens nem valida expiração real.

## Contrato do terminal

| Argumentos de `python3 -B workbench.py` | Saída padrão | Erro padrão | Código |
|---|---|---|---|
| `run --environment environments/local.postman_environment.json --report "meu teste.local.json"` | Três linhas acima | Vazio | 0 |
| `run` | Vazia | Uso e opção obrigatória | 2 |
| Mesmo comando de relatório com arquivo existente somente leitura | Vazia | Cannot create report | 1 |
| `serve --environment environments/sandbox.postman_environment.json` | Endereço local | Vazio | 0 após Ctrl+C |

Escolha um arquivo novo em uma pasta com permissão de escrita. O relatório contém apenas os nomes dos casos e os códigos HTTP. Remova-o quando terminar. O executor Python lê as três consultas da coleção, usa uma porta temporária local e confere status e corpo. Não segue redirecionamentos nem executa JavaScript. Para validar os scripts use o executor de coleções do Postman. O suporte é restrito à coleção fornecida.

## Desenvolvimento e suporte

Execute `python3 -B -m unittest discover -s tests -v`. Os testes cobrem caminhos com espaços, opção ausente e arquivo somente leitura. Para reverter uma mudança, pare o servidor e restaure a última revisão validada do executor, ambientes e coleção juntos em um PR de reversão.

The Good Coder Labs · Manutenção por [LuccaGianKolenez](https://github.com/LuccaGianKolenez) · [MIT](LICENSE) · [Segurança](SECURITY.md) · [Histórico](CHANGELOG.md) · [Contribuição](https://github.com/thegoodcoder-labs/.github/blob/main/CONTRIBUTING.md) · [Conduta](https://github.com/thegoodcoder-labs/.github/blob/main/CODE_OF_CONDUCT.md) · [Marca](https://github.com/thegoodcoder-labs/.github/blob/main/TRADEMARKS.md). A referência ao Postman indica interoperabilidade, sem endosso.
