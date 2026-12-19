import { App, Switch, Tooltip } from "antd";
import {
  SharedAvatarMark,
  SharedResourceBadge,
} from "../../../components/SharedResourceBadge";
import { Trash2 } from "lucide-react";
import { useTranslation } from "react-i18next";
import {
  connectorsApi,
  type ConnectorCatalogEntry,
  type ConnectorInstance,
} from "../../../api/modules/connectors";
import { connectorCardId } from "./connectorCardId";
import { useCurrentUser } from "../../../hooks/useCurrentUser";
import {
  CONNECTOR_AVATAR_PRESETS,
  ResourceAvatar,
} from "../../../components/AvatarPicker";
import {
  LingDaWorkCard,
  LingDaWorkCardFooter,
  LingDaWorkCardFooterRight,
  LingDaWorkCardFooterStart,
  LingDaWorkCardHeader,
  LingDaWorkCardHeaderActions,
  LingDaWorkCardHint,
  LingDaWorkCardIcon,
  LingDaWorkCardIconBtn,
  LingDaWorkCardId,
  LingDaWorkCardName,
  LingDaWorkCardNameRow,
  LingDaWorkCardState,
  LingDaWorkCardTitleBlock,
  LingDaWorkCardDesc,
} from "../../../components/LingDaWorkCard";
import { ConnectorLogo, connectorAccent } from "./connectorDefs";
import styles from "./index.module.less";

interface ConnectorInstanceCardProps {
  instance: ConnectorInstance;
  catalogEntry: ConnectorCatalogEntry | undefined;
  onEdit: (instance: ConnectorInstance) => void;
  onChanged: () => void | Promise<void>;
}

export function ConnectorInstanceCard({
  instance,
  catalogEntry,
  onEdit,
  onChanged,
}: ConnectorInstanceCardProps) {
  const { t } = useTranslation();
  const { modal, message } = App.useApp();
  const user = useCurrentUser();
  const accent = catalogEntry ? connectorAccent(catalogEntry) : "#8c8c8c";
  const isOwner = user?.id === instance.owner_user_id;
  const ownerLabel =
    instance.owner_display_name || instance.owner_username || "";
  const editable =
    instance.can_manage &&
    (catalogEntry != null || (instance.kind === "custom-mcp" && isOwner));
  const active = instance.status === "active";

  const handleDelete = () => {
    modal.confirm({
      title: t("connectors.deleteConfirm", { name: instance.display_name }),
      okText: t("common.delete"),
      okButtonProps: { danger: true },
      cancelText: t("common.cancel"),
      onOk: async () => {
        await connectorsApi.deleteInstance(instance.instance_id);
        message.success(t("connectors.deleteSuccess", "已删除"));
        await onChanged();
      },
    });
  };

  const handleToggle = async (enabled: boolean) => {
    try {
      await connectorsApi.patchInstance(instance.instance_id, {
        status: enabled ? "active" : "disabled",
      });
      message.success(
        enabled
          ? t("connectors.enableSuccess", "已启用")
          : t("connectors.disableSuccess", "已停用"),
      );
      await onChanged();
    } catch (error) {
      console.error(error);
      message.error(t("connectors.toggleFailed", "更新失败"));
    }
  };

  const desc =
    instance.description ||
    catalogEntry?.description ||
    catalogEntry?.name ||
    instance.kind;

  return (
    <LingDaWorkCard
      clickable={editable}
      style={{ "--connector-accent": accent } as React.CSSProperties}
      onClick={() => editable && onEdit(instance)}
      role={editable ? "button" : undefined}
      tabIndex={editable ? 0 : -1}
      onKeyDown={(e) => e.key === "Enter" && editable && onEdit(instance)}
    >
      <LingDaWorkCardHeader>
        <SharedAvatarMark
          shared={instance.shared}
          owned={isOwner}
          ownerName={ownerLabel}
        >
          <LingDaWorkCardIcon style={{ color: accent, background: "transparent" }}>
            {instance.kind === "custom-mcp" &&
            (instance.avatar_url || instance.avatar_icon) ? (
              <ResourceAvatar
                url={instance.avatar_url}
                icon={instance.avatar_icon}
                presets={CONNECTOR_AVATAR_PRESETS}
                className={styles.customMcpAvatarMark}
              />
            ) : (
              <ConnectorLogo
                kind={instance.kind}
                icon={catalogEntry?.icon}
                size={44}
              />
            )}
          </LingDaWorkCardIcon>
        </SharedAvatarMark>
        <LingDaWorkCardTitleBlock>
          <LingDaWorkCardNameRow>
            <LingDaWorkCardName title={instance.display_name}>
              {instance.display_name}
            </LingDaWorkCardName>
            <LingDaWorkCardState
              style={
                active
                  ? { color: "#52c41a", background: "rgba(82, 196, 26, 0.12)" }
                  : undefined
              }
            >
              {active ? t("common.enabled") : t("common.disabled")}
            </LingDaWorkCardState>
            <SharedResourceBadge
              shared={instance.shared && isOwner}
              owned
              ownerName={ownerLabel}
            />
          </LingDaWorkCardNameRow>
          <LingDaWorkCardId
            value={instance.instance_id}
            display={connectorCardId(instance.instance_id)}
            label={t("skills.idLabel")}
            copyTitle={
              connectorCardId(instance.instance_id) === instance.instance_id
                ? t("skills.copyId")
                : instance.instance_id
            }
          />
        </LingDaWorkCardTitleBlock>
        {instance.can_manage ? (
          <LingDaWorkCardHeaderActions
            onClick={(e) => e.stopPropagation()}
            onKeyDown={(e) => e.stopPropagation()}
          >
            <Switch
              size="small"
              checked={active}
              onChange={(enabled) => void handleToggle(enabled)}
            />
          </LingDaWorkCardHeaderActions>
        ) : null}
      </LingDaWorkCardHeader>

      <LingDaWorkCardDesc title={desc}>{desc || "\u00a0"}</LingDaWorkCardDesc>

      <LingDaWorkCardFooter>
        <LingDaWorkCardFooterStart>
          <LingDaWorkCardHint>
            {!instance.has_credentials
              ? t("connectors.noCredentials", "缺少凭证")
              : editable
              ? t("connectors.clickToManage", "点击管理此连接")
              : t("connectors.sharedReadonly", "共享连接器，仅所有者可管理")}
          </LingDaWorkCardHint>
        </LingDaWorkCardFooterStart>
        {instance.can_manage ? (
          <LingDaWorkCardFooterRight
            onClick={(e) => e.stopPropagation()}
            onKeyDown={(e) => e.stopPropagation()}
          >
            <Tooltip title={t("common.delete")} mouseEnterDelay={0.5}>
              <LingDaWorkCardIconBtn
                onClick={handleDelete}
                aria-label={t("common.delete")}
              >
                <Trash2 size={13} />
              </LingDaWorkCardIconBtn>
            </Tooltip>
          </LingDaWorkCardFooterRight>
        ) : null}
      </LingDaWorkCardFooter>
    </LingDaWorkCard>
  );
}
