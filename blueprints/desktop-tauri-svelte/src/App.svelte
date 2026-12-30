<script lang="ts">
  import { invoke } from "@tauri-apps/api/core";
  import type { AppInfo } from "./types";

  let info = $state<AppInfo | null>(null);
  let error = $state<string | null>(null);

  async function loadInfo() {
    error = null;
    try {
      info = await invoke<AppInfo>("app_info");
    } catch (reason) {
      error = reason instanceof Error ? reason.message : String(reason);
    }
  }
</script>

<main>
  <h1>TSIR Desktop Sample</h1>
  <p>Sample only. Not built or tested with a desktop toolchain.</p>
  <button type="button" onclick={loadInfo}>Load app info</button>
  {#if info}
    <p>{info.name} {info.version}</p>
  {/if}
  {#if error}
    <p role="alert">{error}</p>
  {/if}
</main>

<style>
  main {
    font-family: system-ui, sans-serif;
    margin: 2rem;
    max-width: 40rem;
  }
</style>
