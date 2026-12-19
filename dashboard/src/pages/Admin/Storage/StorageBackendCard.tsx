/**
 * StorageBackendCard — display card for one configured StorageBackendRow in the my-storage tab.
 *
 * Shows type icon (from STORAGE_TYPE_DEFS), name, kind, bucket/region/key info,
 * enabled toggle, edit and delete actions.
 */
import { useState, type CSSProperties } from "react";
import { App, Switch, Tooltip } from "antd";
import { Activity, FolderOpen, Pencil, Trash2 } from "lucide-react";
import { useTranslation } from "react-i18next";
import { request } from "../../../api/request";
import { apiErrorMessage, parseApiError } from "../../../utils/apiError";
import {
  LingDaWorkCard,
  LingDaWorkCardDesc,
  LingDaWorkCardFooter,
  LingDaWorkCardFooterRight,
  LingDaWorkCardFooterStart,
  LingDaWorkCardHeader,
  LingDaWorkCardHeaderActions,
  LingDaWorkCardIcon,
  LingDaWorkCardIconBtn,
  LingDaWorkCardId,
  LingDaWorkCardName,
  LingDaWorkCardNameRow,
  LingDaWorkCardState,
  LingDaWorkCardTitleBlock,
} from "../../../components/LingDaWorkCard";
import {
  findStorageTypeDef,
  storageKindGroup,
  type StorageBackendRow,
} from "./useStorageBackends";
import { StorageBackendDrawer } from "./StorageBackendModal";
import { StorageBrowseDrawer } from "./StorageBrowseDrawer";
import { storageProbeMessage } from "./storageProbeMessage";
import styles from "./storage.module.less";

interface StorageBackendCardProps {
  backend: StorageBackendRow;
  onSaved: () => void | Promise<void>;
  isNew?: boolean;
}

export function StorageBackendCard({
  backend,
  onSaved,
  isNew,
}: StorageBackendCardProps) {
  const { t } = useTranslation();
  const { modal, message } = App.useApp();
  const [editOpen, setEditOpen] = useState(false);
  const [browseOpen, setBrowseOpen] = useState(false);
  const [toggling, setToggling] = useState(false);
  const [testing, setTesting] = useState(false);

  const typeDef = findStorageTypeDef(backend.kind);
  const accent = typeDef?.color ?? "#8c8c8c";
  const icon = typeDef?.icon ?? null;
  const group = storageKindGroup(backend.kind);

  const handleToggle = async (next: boolean) => {
    setToggling(true);
    try {
      await request(`/admin/storage-backends/${backend.id}`, {
        method: "PATCH",
        body: JSON.stringify({ enabled: next }),
      });
      await onSaved();
      if (
        next &&
        (backend.kind === "docker" ||
          backend.kind === "opensandbox" ||
          backend.kind === "e2b_compat")
      ) {
        setTesting(true);
        const hide = message.loading(
          t(
            backend.kind === "opensandbox"
              ? "storage.opensandboxInstalling"
              : backend.kind === "e2b_compat"
              ? "storage.e2bCompatProbing"
              : "storage.dockerPulling",
          ),
          0,
        );
        try {
          const result = await request<{
            ok: boolean;
            message?: string;
            message_key?: string;
          }>(`/admin/storage-backends/${backend.id}/test`, { method: "POST" });
          hide();
          if (result.ok) {
            message.success(
              storageProbeMessage(result, t, "storage.testSuccess"),
            );
          } else {
            message.error(storageProbeMessage(result, t, "storage.testFailed"));
          }
        } catch (err) {
          hide();
          message.error(
            err instanceof Error ? err.message : t("storage.testFailed"),
          );
        } finally {
          setTesting(false);
        }
      }
    } catch {
      message.error(t("storage.toggleFailed"));
    } finally {
      setToggling(false);
    }
  };

  const handleDelete = () => {
    modal.confirm({
      title: t("storage.deleteTitle"),
      content: t("storage.deleteConfirm", { name: backend.name }),
      okText: t("common.delete"),
      okButtonProps: { danger: true },
      cancelText: t("common.cancel"),
      onOk: async () => {
        try {
          await request(`/admin/storage-backends/${backend.id}`, {
            method: "DELETE",
          });
          message.success(t("storage.deleteSuccess", { name: backend.name }));
          await onSaved();
        } catch (err) {
          const parsed = parseApiError(err);
          const agents = parsed?.details?.agents;
          if (
            parsed?.code === "STORAGE_BACKEND_REFERENCED" &&
            Array.isArray(agents) &&
            agents.length > 0
          ) {
            const names = agents
              .map((row) =>
                row &&
                typeof row === "object" &&
                "name" in row &&
                typeof (row as { name: unknown }).name === "string"
                  ? (row as { name: string }).name
                  : "",
              )
              .filter(Boolean)
              .join("、");
            message.error(t("storage.deleteReferenced", { names }));
            return;
          }
          message.error(apiErrorMessage(err, t("common.deleteFailed"), t));
        }
      },
    });
  };

  const bucketField = typeDef?.fields.find((f) => f.key === "bucket");
  const endpointField = typeDef?.fields.find((f) => f.key === "endpoint");
  const isConfigured =
    !!backend.access_key || !!backend.bucket || !!backend.endpoint;
  const primaryInfo = backend.bucket || backend.endpoint || "—";
  const primaryLabelKey =
    !backend.bucket && backend.endpoint
      ? endpointField?.labelKey ?? "storage.endpointLabel"
      : bucketField?.labelKey ?? "storage.bucketLabel";
  const kindLine = [
    typeDef ? t(typeDef.nameKey) : backend.kind,
    group ? t(group.titleKey) : null,
  ]
    .filter(Boolean)
    .join(" · ");
  const descParts = [
    kindLine,
    `${t(primaryLabelKey)}: ${primaryInfo !== "—" ? primaryInfo : "—"}`,
    backend.region ? `${t("storage.regionLabel")}: ${backend.region}` : null,
    backend.note || null,
  ].filter(Boolean);
  const desc = descParts.join(" · ");

  const handleTest = async () => {
    setTesting(true);
    try {
      const result = await request<{
        ok: boolean;
        message?: string;
        message_key?: string;
      }>(`/admin/storage-backends/${backend.id}/test`, { method: "POST" });
      if (result.ok) {
        message.success(storageProbeMessage(result, t, "storage.testSuccess"));
      } else {
        message.error(storageProbeMessage(result, t, "storage.testFailed"));
      }
    } catch (err) {
      message.error(
        err instanceof Error ? err.message : t("storage.testFailed"),
      );
    } finally {
      setTesting(false);
    }
  };

  return (
    <>
      <LingDaWorkCard
        className={isNew ? styles.backendCardNew : undefined}
        style={
          {
            opacity: backend.enabled ? 1 : 0.65,
            "--catalog-accent": accent,
          } as CSSProperties
        }
      >
        <LingDaWorkCardHeader>
          <LingDaWorkCardIcon style={{ color: accent, background: "transparent" }}>
            {icon}
          </LingDaWorkCardIcon>
          <LingDaWorkCardTitleBlock>
            <LingDaWorkCardNameRow>
              <LingDaWorkCardName>{backend.name}</LingDaWorkCardName>
              <LingDaWorkCardState
                style={
                  isConfigured
                    ? {
                        color: "#52c41a",
                        background: "rgba(82, 196, 26, 0.12)",
                      }
                    : {
                        color: "#fa8c16",
                        background: "rgba(250, 140, 22, 0.12)",
                      }
                }
              >
                {isConfigured
                  ? t("storage.configured")
                  : t("storage.notConfigured")}
              </LingDaWorkCardState>
            </LingDaWorkCardNameRow>
            <LingDaWorkCardId
              value={String(backend.id)}
              label={t("skills.idLabel")}
              copyTitle={t("skills.copyId")}
            />
          </LingDaWorkCardTitleBlock>
          <LingDaWorkCardHeaderActions>
            <Switch
              size="small"
              checked={backend.enabled}
              loading={toggling}
              onChange={(c) => void handleToggle(c)}
            />
          </LingDaWorkCardHeaderActions>
        </LingDaWorkCardHeader>

        <LingDaWorkCardDesc title={desc}>{desc || "\u00a0"}</LingDaWorkCardDesc>

        <LingDaWorkCardFooter>
          <LingDaWorkCardFooterStart />
          <LingDaWorkCardFooterRight>
            <Tooltip
              title={
                backend.previewable === false
                  ? t("storage.browseDisabled")
                  : t("storage.browse")
              }
            >
              <LingDaWorkCardIconBtn
                aria-label={t("storage.browse")}
                disabled={backend.previewable === false}
                onClick={() => setBrowseOpen(true)}
              >
                <FolderOpen size={14} />
              </LingDaWorkCardIconBtn>
            </Tooltip>
            <Tooltip title={t("storage.testAvailability")}>
              <LingDaWorkCardIconBtn
                aria-label={t("storage.testAvailability")}
                disabled={testing}
                onClick={() => void handleTest()}
              >
                <Activity size={14} />
              </LingDaWorkCardIconBtn>
            </Tooltip>
            <Tooltip title={t("common.edit")}>
              <LingDaWorkCardIconBtn
                aria-label={t("common.edit")}
                onClick={() => setEditOpen(true)}
              >
                <Pencil size={14} />
              </LingDaWorkCardIconBtn>
            </Tooltip>
            <Tooltip title={t("common.delete")}>
              <LingDaWorkCardIconBtn
                aria-label={t("common.delete")}
                onClick={handleDelete}
              >
                <Trash2 size={14} />
              </LingDaWorkCardIconBtn>
            </Tooltip>
          </LingDaWorkCardFooterRight>
        </LingDaWorkCardFooter>
      </LingDaWorkCard>

      <StorageBackendDrawer
        open={editOpen}
        onClose={() => setEditOpen(false)}
        onSaved={onSaved}
        editing={backend}
      />

      <StorageBrowseDrawer
        open={browseOpen}
        onClose={() => setBrowseOpen(false)}
        backend={backend}
      />
    </>
  );
}
