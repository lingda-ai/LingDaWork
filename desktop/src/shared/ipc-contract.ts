/**
 * Shared IPC contract between main and preload. The renderer only ever sees the
 * typed ``window.lingdaworkDesktop`` bridge; raw ``ipcRenderer`` is never exposed.
 */

export interface ClientSettings {
  /** Launch at login / open at login. */
  launchAtLogin: boolean;
  /** Close-window behaviour: quit vs. keep in tray. */
  closeBehavior: "quit" | "tray";
  /**
   * Device light/dark preference shared with the Dashboard (`system` follows
   * the OS). The Early Window paints from this; the page reports changes back.
   */
  themeBackground: "system" | "light" | "dark";
  /** Whether the shell update check should follow the stable channel only. */
  stableOnly: boolean;
}

export interface PlatformInfo {
  platform: "darwin" | "win32" | "linux";
  arch: string;
  isDesktop: true;
}

export type ShellUpdatePhase = "downloading" | "stopping" | "installing" | "error";

/** Progress for the settings page. The taskbar still mirrors the download. */
export interface ShellUpdateProgress {
  phase: ShellUpdatePhase;
  /** 0–100 while a phase is moving; null when the phase has no quantity. */
  percent: number | null;
}

export interface UpdateCheckResult {
  status: "update-available" | "up-to-date" | "error";
  currentVersion: string;
  latestVersion: string | null;
  error: string | null;
}

/** A JWT minted by the shell from the stored device credential. */
export interface IssuedSession {
  access_token: string;
  expires_in: number;
}

/**
 * Loopback WebSocket relay (§5.2). A custom scheme cannot carry a handshake,
 * so the page dials this instead of ``lingdawork://app/api/…``.
 */
export interface WsRelayEndpoint {
  /** ``ws://127.0.0.1:<port>/<token>`` — append ``/api/…`` to it. */
  baseUrl: string;
  /** Random per-launch path segment; the relay refuses every other path. */
  token: string;
}

/** Theme for the *native* window controls (traffic lights / caption buttons). */
export interface WindowChromeTheme {
  /** Resolved mode the page is showing. */
  mode: "light" | "dark";
  /** The user's preference; kept so "system" keeps following the OS. */
  scheme?: "system" | "light" | "dark";
}

export const IPC_CHANNELS = {
  getPlatformInfo: "lingdawork:get-platform-info",
  openDirectoryPicker: "lingdawork:open-directory-picker",
  openFilePicker: "lingdawork:open-file-picker",
  onBackendReady: "lingdawork:backend-ready",
  updateProgress: "lingdawork:update-progress",
  windowChromeTheme: "lingdawork:window-chrome-theme",
  windowChromeFullscreen: "lingdawork:window-chrome-fullscreen",
  clientSettingsGet: "lingdawork:client-settings:get",
  clientSettingsSet: "lingdawork:client-settings:set",
  wsEndpoint: "lingdawork:ws-endpoint",
  checkForUpdates: "lingdawork:check-for-updates",
  /** Page already confirmed. No arguments: the shell re-selects the release. */
  installUpdate: "lingdawork:install-update",
  windowsMenuModel: "lingdawork:windows-menu:model",
  windowsMenuInvoke: "lingdawork:windows-menu:invoke",
  /** Linux square caption buttons. No-op on the other platforms. */
  windowMinimize: "lingdawork:window-minimize",
  windowToggleMaximize: "lingdawork:window-toggle-maximize",
  windowClose: "lingdawork:window-close",
  windowIsMaximized: "lingdawork:window-is-maximized",
  windowMaximized: "lingdawork:window-maximized",
  sessionRegister: "lingdawork:session:register",
  sessionRenew: "lingdawork:session:renew",
  sessionRevoke: "lingdawork:session:revoke",
} as const;
