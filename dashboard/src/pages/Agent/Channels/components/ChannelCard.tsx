import { Switch, Tooltip } from "antd";
import { CheckCircle, Loader2, Plug } from "lucide-react";
import { useTranslation } from "react-i18next";
import { useServerTimezone } from "@/hooks/useServerTimezone";
import { formatServerDateTime } from "@/utils/formatMessageTime";
import {
  LingDaWorkCard,
  LingDaWorkCardDesc,
  LingDaWorkCardFooter,
  LingDaWorkCardFooterStart,
  LingDaWorkCardHeader,
  LingDaWorkCardHeaderActions,
  LingDaWorkCardHint,
  LingDaWorkCardIcon,
  LingDaWorkCardName,
  LingDaWorkCardNameRow,
  LingDaWorkCardState,
  LingDaWorkCardTitleBlock,
} from "../../../../components/LingDaWorkCard";
import {
  CHANNEL_DESCRIPTIONS,
  CHANNEL_LABEL_KEYS,
  CHANNEL_LABELS,
  CHANNEL_ICONS,
  type ChannelKey,
} from "./constants";
import type { ChannelRow } from "../useChannels";

interface ChannelCardProps {
  channelKey: ChannelKey;
  /** True if the agent has an enabled channel row for this kind. */
  enabled: boolean;
  /** True if the agent has any channel row for this kind (enabled or not). */
  hasChannel: boolean;
  isHover: boolean;
  enableLoading?: boolean;
  testLoading?: boolean;
  testResult?: { ok: boolean; error?: string } | null;
  runtime?: ChannelRow["runtime"];
  onClick: () => void;
  onMouseEnter: () => void;
  onMouseLeave: () => void;
  onToggleEnabled: (channelKey: ChannelKey, checked: boolean) => void;
}

export function ChannelCard({
  channelKey,
  enabled,
  hasChannel,
  enableLoading,
  testLoading,
  testResult,
  runtime,
  onClick,
  onMouseEnter,
  onMouseLeave,
  onToggleEnabled,
}: ChannelCardProps) {
  const { t } = useTranslation();
  const timeZone = useServerTimezone();
  const icon = CHANNEL_ICONS[channelKey];
  const labelKey = CHANNEL_LABEL_KEYS[channelKey];
  const label = labelKey
    ? t(labelKey)
    : CHANNEL_LABELS[channelKey] ?? channelKey;

  const renderStatus = () => {
    if (testLoading) {
      return (
        <LingDaWorkCardState>
          <Loader2 size={12} style={{ marginRight: 4 }} />
          {t("channels.checking")}
        </LingDaWorkCardState>
      );
    }
    if (testResult) {
      if (testResult.ok) {
        return (
          <LingDaWorkCardState tone="success">
            {t("channels.connected")}
          </LingDaWorkCardState>
        );
      }
      return (
        <Tooltip title={testResult.error ?? t("common.unknownError")}>
          <LingDaWorkCardState tone="danger">
            <Plug size={12} style={{ marginRight: 4 }} />
            {t("channels.disconnected")}
          </LingDaWorkCardState>
        </Tooltip>
      );
    }
    if (enabled && runtime && !runtime.connected) {
      return (
        <Tooltip title={runtime.error ?? t("channels.unknownReason")}>
          <LingDaWorkCardState tone="danger">
            <Plug size={12} style={{ marginRight: 4 }} />
            {t("channels.disconnected")}
          </LingDaWorkCardState>
        </Tooltip>
      );
    }
    if (enabled && runtime?.connected) {
      return (
        <LingDaWorkCardState tone="success">
          {t("channels.connected")}
        </LingDaWorkCardState>
      );
    }
    if (enabled) {
      return (
        <LingDaWorkCardState tone="success">
          {t("channels.channelEnabled")}
        </LingDaWorkCardState>
      );
    }
    return <LingDaWorkCardState>{t("common.disabled")}</LingDaWorkCardState>;
  };

  const healthHint = runtime?.last_inbound_at
    ? `${t("channels.lastInbound", {
        time: formatServerDateTime(runtime.last_inbound_at, timeZone),
      })} · ${t("channels.channelHealth", {
        reconnect: runtime.reconnect_count ?? 0,
        stale: runtime.dropped_stale ?? 0,
        duplicate: runtime.dropped_duplicate ?? 0,
      })}`
    : null;

  return (
    <LingDaWorkCard
      clickable
      onClick={onClick}
      onMouseEnter={onMouseEnter}
      onMouseLeave={onMouseLeave}
    >
      <LingDaWorkCardHeader centered>
        <LingDaWorkCardIcon style={{ background: "transparent" }}>
          {icon ? (
            <img
              src={icon}
              alt={label}
              style={{
                width: "100%",
                height: "100%",
                objectFit: "contain",
                display: "block",
                borderRadius: "inherit",
              }}
            />
          ) : (
            <CheckCircle size={26} />
          )}
        </LingDaWorkCardIcon>
        <LingDaWorkCardTitleBlock>
          <LingDaWorkCardNameRow>
            <LingDaWorkCardName>{label}</LingDaWorkCardName>
            {renderStatus()}
          </LingDaWorkCardNameRow>
        </LingDaWorkCardTitleBlock>
        <LingDaWorkCardHeaderActions onClick={(e) => e.stopPropagation()}>
          <Tooltip
            title={!hasChannel ? t("channels.clickCardToEdit") : undefined}
          >
            <Switch
              size="small"
              checked={enabled}
              loading={enableLoading}
              disabled={!hasChannel && !enabled}
              onChange={(checked) => onToggleEnabled(channelKey, checked)}
            />
          </Tooltip>
        </LingDaWorkCardHeaderActions>
      </LingDaWorkCardHeader>

      <LingDaWorkCardDesc>
        {CHANNEL_DESCRIPTIONS[channelKey] ||
          t(`channels.intro_${channelKey}`, label)}
      </LingDaWorkCardDesc>

      <LingDaWorkCardFooter>
        <LingDaWorkCardFooterStart>
          <LingDaWorkCardHint title={healthHint ?? undefined}>
            {healthHint || t("channels.clickToEdit")}
          </LingDaWorkCardHint>
        </LingDaWorkCardFooterStart>
      </LingDaWorkCardFooter>
    </LingDaWorkCard>
  );
}
