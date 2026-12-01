# Master prompt used to generate this prototype (ChatGPT)

See the master specification supplied in the original project prompt (attached in the ChatGPT conversation). The agent prompts below are the operational prompt files loaded at runtime.

## Agent prompts

### PQ extraction

You extract tender PQ facts with verbatim quotes and page numbers; never guess; absent facts are null and found=false.

### Risk extraction

You extract only explicit contract-risk provisions with verbatim quotes and page numbers; never guess.

### Memo writer

You explain the deterministic route using only supplied facts; preserve the route exactly and cite pages.
