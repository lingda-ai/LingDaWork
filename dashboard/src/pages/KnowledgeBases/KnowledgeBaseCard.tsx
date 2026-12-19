import type { MenuProps } from "antd";
import { Dropdown, Tooltip } from "antd";
import { MoreHorizontal, Waypoints } from "lucide-react";
import { useTranslation } from "react-i18next";

import type { KnowledgeBase } from "../../api/modules/knowledgeBases";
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
  LingDaWorkCardMoreBtn,
  LingDaWorkCardName,
  LingDaWorkCardNameRow,
  LingDaWorkCardOutlineBtn,
  LingDaWorkCardState,
  LingDaWorkCardTitleBlock,
} from "../../components/LingDaWorkCard";
import {
  SharedAvatarMark,
  SharedResourceBadge,
} from "../../components/SharedResourceBadge";
import { KnowledgeBaseAvatar } from "./knowledgeIcons";
import styles from "./index.module.less";

function formatKnowledgeOwner(
  base: Pick<
    KnowledgeBase,
    "owner_display_name" | "owner_username" | "owner_user_id"
  >,
): string {
  const displayName = base.owner_display_name?.trim() || "";
  const username = base.owner_username?.trim() || "";
  return displayName || username || String(base.owner_user_id);
}

interface KnowledgeBaseCardProps {
  base: KnowledgeBase;
  owned: boolean;
  usable: boolean;
  menuItems?: MenuProps["items"];
  onOpen: (base: KnowledgeBase) => void;
  onOpenGraph?: (base: KnowledgeBase) => void;
  onAddToChat: (base: KnowledgeBase) => void;
}

export function KnowledgeBaseCard({
  base,
  owned,
  usable,
  menuItems,
  onOpen,
  onOpenGraph,
  onAddToChat,
}: KnowledgeBaseCardProps) {
  const { t } = useTranslation();
  const ownerName = formatKnowledgeOwner(base);
  const hasPortrait = Boolean(base.icon_url?.trim());
  const hasMenu = Boolean(menuItems?.some((item) => item && "key" in item));

  return (
    <LingDaWorkCard
      clickable
      role="button"
      tabIndex={0}
      onClick={() => onOpen(base)}
      onKeyDown={(event) => {
        if (event.target !== event.currentTarget) return;
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          onOpen(base);
        }
      }}
    >
      <LingDaWorkCardHeader>
        <SharedAvatarMark
          shared={base.shared}
          owned={owned}
          ownerName={ownerName}
        >
          <LingDaWorkCardIcon
            style={{
              color: "var(--fn-color-brand)",
              background: "transparent",
              boxShadow: "none",
            }}
          >
            <KnowledgeBaseAvatar
              iconUrl={base.icon_url}
              iconName={base.icon_name}
              size={hasPortrait ? 42 : 22}
            />
          </LingDaWorkCardIcon>
        </SharedAvatarMark>
        <LingDaWorkCardTitleBlock>
          <LingDaWorkCardNameRow>
            <LingDaWorkCardName>{base.name}</LingDaWorkCardName>
            {base.default_open ? (
              <LingDaWorkCardState>
                {t("knowledgeBases.defaultOpenBadge")}
              </LingDaWorkCardState>
            ) : null}
            <SharedResourceBadge
              shared={base.shared && owned}
              owned
              ownerName={ownerName}
            />
          </LingDaWorkCardNameRow>
          <LingDaWorkCardId
            value={base.id}
            label={t("knowledgeBases.baseId")}
            copyTitle={t("knowledgeBases.copyBaseId")}
          />
        </LingDaWorkCardTitleBlock>
        {hasMenu ? (
          <LingDaWorkCardHeaderActions>
            <Dropdown
              menu={{ items: menuItems }}
              trigger={["click"]}
              placement="bottomRight"
            >
              <LingDaWorkCardMoreBtn
                aria-label={t("common.more")}
                onClick={(event) => event.stopPropagation()}
              >
                <MoreHorizontal size={15} />
              </LingDaWorkCardMoreBtn>
            </Dropdown>
          </LingDaWorkCardHeaderActions>
        ) : null}
      </LingDaWorkCardHeader>

      <LingDaWorkCardDesc
        title={base.description || t("knowledgeBases.noDescription")}
      >
        {base.description || t("knowledgeBases.noDescription")}
      </LingDaWorkCardDesc>

      <LingDaWorkCardFooter>
        <LingDaWorkCardFooterStart>
          <span className={styles.catalogMeta}>
            {t("knowledgeBases.documentCount", { count: base.doc_count })}
            {" · "}
            {t("knowledgeBases.createdBy", { name: ownerName })}
          </span>
        </LingDaWorkCardFooterStart>
        {usable || onOpenGraph ? (
          <LingDaWorkCardFooterRight>
            {onOpenGraph ? (
              <Tooltip title={t("knowledgeBases.graphView")}>
                <span>
                  <LingDaWorkCardIconBtn
                    aria-label={t("knowledgeBases.graphView")}
                    onClick={(event) => {
                      event.stopPropagation();
                      onOpenGraph(base);
                    }}
                  >
                    <Waypoints size={16} />
                  </LingDaWorkCardIconBtn>
                </span>
              </Tooltip>
            ) : null}
            {usable ? (
              <LingDaWorkCardOutlineBtn
                onClick={(event) => {
                  event.stopPropagation();
                  onAddToChat(base);
                }}
              >
                {t("knowledgeBases.addToChat")}
              </LingDaWorkCardOutlineBtn>
            ) : null}
          </LingDaWorkCardFooterRight>
        ) : null}
      </LingDaWorkCardFooter>
    </LingDaWorkCard>
  );
}
