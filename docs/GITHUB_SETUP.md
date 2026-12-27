# GitHub page setup (maintainers)

1. **Rename the repository** to `typeitmessy` (Settings → General). The links in this repo expect that name. GitHub redirects the old address.
2. **Description:** Free local MCP server and prompt improver: type messy, get a clear AI prompt with the right industry keywords. Claude, ChatGPT, Cursor, Gemini.
3. **Topics** (GitHub allows 20): `mcp` `mcp-server` `model-context-protocol` `prompt-engineering` `prompt-improver` `prompt-optimizer` `prompt-generator` `prompt-templates` `ai-prompts` `claude` `claude-code` `claude-desktop` `chatgpt` `cursor` `gemini` `llm` `ai-tools` `developer-tools` `roleplay-prompts` `swedish`
4. **Social preview:** Settings → General → upload `assets/social-preview.png`.

With the GitHub CLI:

```sh
gh repo rename typeitmessy -R hugowallsten/askmessy
gh repo edit hugowallsten/typeitmessy --description "Free local MCP server and prompt improver: type messy, get a clear AI prompt with the right industry keywords. Claude, ChatGPT, Cursor, Gemini." \
  --add-topic mcp --add-topic mcp-server --add-topic model-context-protocol --add-topic prompt-engineering --add-topic prompt-improver --add-topic prompt-optimizer --add-topic prompt-generator --add-topic prompt-templates --add-topic ai-prompts --add-topic claude --add-topic claude-code --add-topic claude-desktop --add-topic chatgpt --add-topic cursor --add-topic gemini --add-topic llm --add-topic ai-tools --add-topic developer-tools --add-topic roleplay-prompts --add-topic swedish
```
