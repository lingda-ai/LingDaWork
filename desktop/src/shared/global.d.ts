import type { EarlyShellBridge } from "../preload/early";
import type { LingDaWorkDesktopBridge } from "../preload/index";

declare global {
  interface Window {
    lingdaworkDesktop?: LingDaWorkDesktopBridge;
    /**
     * Bridge for the shell's own pages (splash + fatal error). Those pages are
     * separate documents from the Dashboard and expose one method, not the
     * Dashboard's API.
     */
    lingdaworkShell?: EarlyShellBridge;
  }
}

export {};
