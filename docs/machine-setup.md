# Preparar a máquina (Windows)

Guia para uma máquina nova trabalhar com Power BI e o Claude Code. Tempo estimado: 30 minutos. A
máquina é sempre Windows: o Power BI Desktop não roda bem fora dele. O passo a passo do repositório
(git, plugin, testes) está no `SETUP.md`; aqui fica o que depende só da máquina.

## 1. Ferramentas base

| Ferramenta | Instalação | Observação |
|---|---|---|
| Git | `winget install Git.Git` | — |
| VS Code | `winget install Microsoft.VisualStudioCode` | configuração pessoal fica local |
| Power BI Desktop | Microsoft Store ou instalador | versão de junho de 2026 (2.155) ou mais nova para o Desktop Bridge (§5) |
| Node.js LTS | `winget install OpenJS.NodeJS.LTS` | 20 ou mais, para as CLIs |
| Python 3 | `winget install Python.Python.3.12` | scripts do plugin e `pytest` |
| Claude Code | abaixo | a CLI é necessária mesmo com a extensão do VS Code (comandos `claude plugin`) |

Instale a CLI do Claude Code e garanta a pasta dela no PATH (o instalador nem sempre a inclui):

```powershell
irm https://claude.ai/install.ps1 | iex
$bin = "$env:USERPROFILE\.local\bin"
$user = [Environment]::GetEnvironmentVariable('Path','User')
if (($user -split ';') -notcontains $bin) { [Environment]::SetEnvironmentVariable('Path', "$($user.TrimEnd(';'));$bin", 'User') }
```

Abra um terminal **novo** e confira `claude --version`. Depois de instalar o Node, também em
terminal novo, instale as CLIs do Power BI:

```powershell
npm install -g @microsoft/powerbi-report-authoring-cli@latest @microsoft/powerbi-desktop-bridge-cli@latest
powerbi-report-author --version
powerbi-desktop --version
```

## 2. Plugins do Claude Code

O marketplace `microsoft/skills-for-fabric` e o plugin `powerbi-authoring@fabric-collection` estão
declarados no `.claude/settings.json` do repositório; aceite a instalação quando o Claude Code
oferecer. Manualmente:

```
claude plugin marketplace add microsoft/skills-for-fabric
claude plugin install powerbi-authoring@fabric-collection
claude plugin update powerbi-authoring@fabric-collection
```

O `update` exige o `@marketplace`. Essas skills nunca são copiadas para o repositório. O plugin
`pbi-forge` tem instalação própria (`SETUP.md`); nela, **`--scope user` é obrigatório**: sem ele o
`update` atinge só o escopo da pasta atual e deixa o do usuário velho, sem aviso.

`"autoUpdate": true` no marketplace só vale se a pasta for confiável **na CLI** (rode `claude` uma
vez no terminal e aceite o diálogo; a confiança da extensão do VS Code não basta), e mesmo assim já
foi observado não atualizar em sessões da extensão. Confira de vez em quando em `claude plugin list`
que as linhas `Scope: user` e `Scope: project` mostram a mesma `Version`; se não, atualize os dois
escopos e rode `/reload-plugins`.

`.claude/settings.json` é o compartilhado e versionado (permissões seguras, marketplaces, plugins);
`.claude/settings.local.json` é pessoal e ignorado.

## 3. Conector MySQL (Connector/NET)

O conector "Banco de dados MySQL" do Power BI Desktop depende do **MySQL Connector/NET**. Baixe o
instalador `.msi` em [dev.mysql.com/downloads/connector/net](https://dev.mysql.com/downloads/connector/net/)
e instale; a versão 26.10.0 foi validada em máquina nova (2026-11) e a 8.0.28, usada antes por
compatibilidade com servidores antigos, deixou de ser obrigatória. Reinicie o Desktop se estava
aberto. Se o servidor do cliente exige VPN, a credencial dela (por exemplo, um arquivo `.ovpn`) é
segredo: guarde fora de qualquer repositório e não compartilhe por canal aberto.

## 4. Conexão SQL cifrada (SSL/TLS)

Para consultar o banco direto por ferramenta SQL (DBeaver, DbGate, dbForge), muitos clientes exigem
conexão cifrada com o servidor validado pelo certificado de CA do provedor. Exemplo para Amazon RDS
(substitua `<região>`, por exemplo `us-east-1`). O certificado **não fica no repositório**: é
público, mas quem mantém o conteúdo é o provedor, então cada máquina baixa da URL oficial.

```powershell
$dir = "$env:USERPROFILE\.certs\aws-rds"
New-Item -ItemType Directory -Force $dir | Out-Null
Invoke-WebRequest https://truststore.pki.rds.amazonaws.com/<região>/<região>-bundle.pem -OutFile "$dir\<região>-bundle.pem"
```

- Nas propriedades da conexão, ative SSL e aponte o campo **CA Certificate** para o arquivo
  (algumas ferramentas pedem em outro campo). Se houver opção de verificar o certificado do
  servidor, ligue.
- Confira no Git Bash (com a VPN, se houver). O resultado deve terminar em
  `Verify return code: 0 (ok)`:

  ```bash
  H=<host-do-banco>
  echo | openssl s_client -starttls mysql -connect $H:3306 -servername $H \
    -CAfile ~/.certs/aws-rds/<região>-bundle.pem 2>/dev/null | grep -E '^Verify return'
  ```

- Já conectado pela ferramenta, `SHOW SESSION STATUS LIKE 'Ssl_version';` deve vir com `Value`
  preenchido (por exemplo `TLSv1.3`). Vazio significa conexão sem SSL.

## 5. Desktop Bridge

Servidor local dentro do processo do Power BI Desktop. É por ele que a CLI `powerbi-desktop`
recarrega o PBIP aberto depois de uma edição e tira screenshot das páginas: o ciclo editar, validar,
recarregar, conferir. Sem ele, o `powerbi-report-author validate` estático funciona mesmo assim.

- Existe a partir do Desktop de **junho de 2026 (2.155.756.0)**; em versão anterior a CLI não
  conecta, então atualize o Desktop. Só funciona no Windows.
- É *preview*, mas vem **ligado por padrão**: não há o que ativar. Não procure "Desktop Bridge" em
  *Recursos em versão preliminar*. Se precisar desligar ou religar, a opção se chama *Enable external
  tool access to Power BI Desktop through secure local APIs* (a fonte diverge entre *Recursos em
  versão preliminar* e *Segurança*, conforme a versão).

Com o Desktop aberto:

```powershell
powerbi-desktop status    # bridgeStatus: "connected"
```

Registro: 2026-11 · testado no Desktop 2.159, sem nenhuma opção marcada

## 6. Checklist final

```powershell
node --version                     # 20 ou mais
python --version
powerbi-report-author --version
powerbi-desktop --version
powerbi-desktop status             # com o Desktop aberto: bridgeStatus "connected"
claude --version
claude plugin list                 # powerbi-authoring@fabric-collection e pbi-forge@ai-analyst
```

Abra o Claude Code na pasta do repositório e peça algo simples (por exemplo, "liste as páginas do
relatório X com o report inspector") para confirmar que as skills `pbi-forge:*` aparecem.

## 7. Problemas conhecidos

### O Desktop não abre: "inicializador de tipo de `PlatformDependentOptions`"

**Sintoma.** Janela "Algo não deu certo" com exceção em `Microsoft.Mashup.Host.Document.PlatformDependentOptions`
ao abrir o Desktop, vazio ou com qualquer `.pbip`. Não cria a pasta
`%LOCALAPPDATA%\Microsoft\Power BI Desktop`, então não há trace para ler. Acontece em máquina nova ou
usuário novo de domínio.

**Causa.** O Power BI chama o **DPAPI** do Windows (criptografia por usuário que protege
credenciais) e recebe `0x80090345`: o usuário ainda não tem **chave mestra do DPAPI** (a pasta
`%APPDATA%\Microsoft\Protect\<SID>` está vazia). Em usuário de domínio, o Windows só cria a primeira
chave depois de fazer backup dela num controlador de domínio e com as credenciais da sessão
atualizadas; quem entrou fora da rede corporativa, com senha em cache, nunca passou por isso.

**Não adianta:** reinstalar ou trocar a versão do Power BI, Visual C++, Windows Update, resetar as
configurações do Power BI.

**Correção (uma vez por usuário):**

1. Conecte a máquina à rede corporativa ou à VPN do domínio.
2. **Bloqueie a tela (Windows+L) e desbloqueie digitando a senha.** PIN e Windows Hello não servem;
   conectar a VPN sozinha pode não bastar.
3. Espere cerca de um minuto e abra o Desktop.
4. Para conferir: feche, **desconecte a VPN** e abra de novo. Tem de abrir, porque a chave fica
   salva na máquina.

**Diagnóstico** (PowerShell do usuário):

```powershell
nltest /dsgetdc:<domínio>          # com VPN deve listar um DC; 1355 = DC inalcançável
Add-Type -AssemblyName System.Security
try { [Security.Cryptography.ProtectedData]::Protect([byte[]](1,2,3), $null, 'CurrentUser') | Out-Null; "DPAPI OK" }
catch { "DPAPI FALHA 0x{0:X8}" -f $_.Exception.InnerException.HResult }   # 0x80090345 = este caso
Get-ChildItem -Force "$env:APPDATA\Microsoft\Protect\$(([Security.Principal.WindowsIdentity]::GetCurrent()).User.Value)"
```

Corrigido, o teste imprime `DPAPI OK` e a pasta passa a ter arquivos com nome de GUID e um
`Preferred`. Dezenas de chaves no mesmo minuto são normais.

**Se voltar.** O Windows renova a chave mestra a cada cerca de 90 dias e pode precisar do DC de
novo: repita os passos 1 a 3. **Se não resolver** com VPN e senha renovada, é da TI do domínio (a
política `ProtectionPolicy` do DPAPI decide sobre o backup local da chave): não aplique por conta
própria.

Registro: 2026-11 · testado no Desktop (2.158 e 2.159, três máquinas novas de domínio)
