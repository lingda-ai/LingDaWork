import { Popconfirm } from "antd";
import { FileCode2, Info, Trash2 } from "lucide-react";
import { useTranslation } from "react-i18next";
import type { SkillPackageSkill } from "../../api/types/skillPackage";
import {
  LingDaWorkCard,
  LingDaWorkCardChip,
  LingDaWorkCardDesc,
  LingDaWorkCardFooter,
  LingDaWorkCardFooterRight,
  LingDaWorkCardFooterStart,
  LingDaWorkCardHeader,
  LingDaWorkCardIcon,
  LingDaWorkCardIconBtn,
  LingDaWorkCardId,
  LingDaWorkCardName,
  LingDaWorkCardNameRow,
  LingDaWorkCardTitleBlock,
} from "../../components/LingDaWorkCard";
import { PackageIcon } from "./PackageIcon";
import skillStyles from "../Agent/Skills/index.module.less";
import styles from "./index.module.less";

interface PackageSkillCardProps {
  skill: SkillPackageSkill;
  canMutate: boolean;
  onClick: () => void;
  onDelete?: () => void;
}

const DEFAULT_COLOR = "var(--fn-color-brand)";

export function PackageSkillCard({
  skill,
  canMutate,
  onClick,
  onDelete,
}: PackageSkillCardProps) {
  const { t } = useTranslation();
  const iconUrl = skill.icon_url || undefined;
  const emoji = skill.emoji;
  const displayName = skill.name;
  const displayDesc = skill.description || t("skills.noDescription");

  return (
    <LingDaWorkCard
      className={skillStyles.shrinkCard}
      clickable
      onClick={onClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => e.key === "Enter" && onClick()}
    >
      <LingDaWorkCardHeader>
        <LingDaWorkCardIcon
          style={{
            color: DEFAULT_COLOR,
            backgroundColor: "transparent",
          }}
        >
          {iconUrl ? (
            <PackageIcon
              iconUrl={iconUrl}
              size={44}
              imageClassName={styles.cardIconImage}
            />
          ) : emoji ? (
            <span style={{ fontSize: 26, lineHeight: 1 }}>{emoji}</span>
          ) : (
            <FileCode2 size={26} strokeWidth={2} />
          )}
        </LingDaWorkCardIcon>
        <LingDaWorkCardTitleBlock>
          <LingDaWorkCardNameRow>
            <LingDaWorkCardName>{displayName}</LingDaWorkCardName>
          </LingDaWorkCardNameRow>
          <LingDaWorkCardId
            value={skill.slug}
            label={t("skills.idLabel")}
            copyTitle={t("skills.copyId")}
          />
        </LingDaWorkCardTitleBlock>
      </LingDaWorkCardHeader>

      <LingDaWorkCardDesc title={displayDesc}>{displayDesc}</LingDaWorkCardDesc>

      <LingDaWorkCardFooter>
        <LingDaWorkCardFooterStart>
          <LingDaWorkCardChip
            onClick={(e) => {
              e.stopPropagation();
              onClick();
            }}
          >
            <Info size={12} />
            {t("common.viewDetail")}
          </LingDaWorkCardChip>
        </LingDaWorkCardFooterStart>
        {canMutate && onDelete ? (
          <LingDaWorkCardFooterRight>
            <Popconfirm
              title={t("skillPackages.deleteSkillConfirm")}
              okText={t("common.delete")}
              cancelText={t("common.cancel")}
              okButtonProps={{ danger: true }}
              onConfirm={onDelete}
            >
              <LingDaWorkCardIconBtn
                onClick={(e) => e.stopPropagation()}
                aria-label={t("common.delete")}
              >
                <Trash2 size={14} />
              </LingDaWorkCardIconBtn>
            </Popconfirm>
          </LingDaWorkCardFooterRight>
        ) : null}
      </LingDaWorkCardFooter>
    </LingDaWorkCard>
  );
}
