import { memo } from "react";
import { Button } from "antd";
import { CheckCircle2, Plus } from "lucide-react";
import { useTranslation } from "react-i18next";
import type {
  ConnectorCatalogEntry,
  ConnectorInstance,
} from "../../../api/modules/connectors";
import { connectorCardId } from "./connectorCardId";
import {
  LingDaWorkCard,
  LingDaWorkCardDesc,
  LingDaWorkCardFlag,
  LingDaWorkCardFooter,
  LingDaWorkCardFooterRight,
  LingDaWorkCardFooterStart,
  LingDaWorkCardHeader,
  LingDaWorkCardHint,
  LingDaWorkCardIcon,
  LingDaWorkCardId,
  LingDaWorkCardName,
  LingDaWorkCardNameRow,
  LingDaWorkCardState,
  LingDaWorkCardTitleBlock,
} from "../../../components/LingDaWorkCard";
import { ConnectorLogo, connectorAccent } from "./connectorDefs";

interface ConnectorCardProps {
  entry: ConnectorCatalogEntry;
  connectedCount?: number;
  connectedInstance?: ConnectorInstance | null;
  onConfigure: (
    entry: ConnectorCatalogEntry,
    instance: ConnectorInstance | null,
  ) => void;
}

export const ConnectorCard = memo(function ConnectorCard({
  entry,
  connectedCount = 0,
  connectedInstance = null,
  onConfigure,
}: ConnectorCardProps) {
  const { t } = useTranslation();
  const accent = connectorAccent(entry);
  const disabled = entry.phase !== "available";
  const isConnected = connectedCount > 0;
  const openTarget = () => {
    if (disabled) return;
    onConfigure(entry, isConnected ? connectedInstance : null);
  };

  return (
    <LingDaWorkCard
      clickable={!disabled}
      style={
        {
          opacity: disabled ? 0.62 : 1,
          cursor: disabled ? "not-allowed" : undefined,
          "--connector-accent": accent,
        } as React.CSSProperties
      }
      onClick={openTarget}
      role="button"
      tabIndex={disabled ? -1 : 0}
      onKeyDown={(e) => e.key === "Enter" && openTarget()}
    >
      <LingDaWorkCardHeader>
        <LingDaWorkCardIcon style={{ color: accent, background: "transparent" }}>
          <ConnectorLogo kind={entry.kind} icon={entry.icon} size={44} />
        </LingDaWorkCardIcon>
        <LingDaWorkCardTitleBlock>
          <LingDaWorkCardNameRow>
            <LingDaWorkCardName title={entry.name}>{entry.name}</LingDaWorkCardName>
            <LingDaWorkCardFlag style={{ color: accent, background: `${accent}18` }}>
              {t(`connectors.category.${entry.category}`, entry.category)}
            </LingDaWorkCardFlag>
            {isConnected ? (
              <LingDaWorkCardState>
                <CheckCircle2 size={12} aria-hidden />
                {t("connectors.configuredBadge", "已连接")}
                {connectedCount > 1 ? ` (${connectedCount})` : ""}
              </LingDaWorkCardState>
            ) : null}
            {disabled ? (
              <LingDaWorkCardState>{t("common.comingSoon")}</LingDaWorkCardState>
            ) : null}
          </LingDaWorkCardNameRow>
          <LingDaWorkCardId
            value={entry.kind}
            display={connectorCardId(entry.kind)}
            label={t("skills.idLabel")}
            copyTitle={
              connectorCardId(entry.kind) === entry.kind
                ? t("skills.copyId")
                : entry.kind
            }
          />
        </LingDaWorkCardTitleBlock>
      </LingDaWorkCardHeader>

      <LingDaWorkCardDesc title={entry.description}>
        {entry.description || "\u00a0"}
      </LingDaWorkCardDesc>

      <LingDaWorkCardFooter>
        <LingDaWorkCardFooterStart>
          {!disabled ? (
            <LingDaWorkCardHint>
              {isConnected && connectedInstance
                ? t("common.edit", "编辑")
                : t("connectors.clickToConnect", "点击连接")}
            </LingDaWorkCardHint>
          ) : null}
        </LingDaWorkCardFooterStart>
        {isConnected && connectedInstance ? (
          <LingDaWorkCardFooterRight>
            <Button
              type="link"
              size="small"
              icon={<Plus size={12} aria-hidden />}
              style={{ padding: 0, height: "auto" }}
              onClick={(e) => {
                e.stopPropagation();
                onConfigure(entry, null);
              }}
              onKeyDown={(e) => e.stopPropagation()}
            >
              {t("common.add", "添加")}
            </Button>
          </LingDaWorkCardFooterRight>
        ) : null}
      </LingDaWorkCardFooter>
    </LingDaWorkCard>
  );
});
