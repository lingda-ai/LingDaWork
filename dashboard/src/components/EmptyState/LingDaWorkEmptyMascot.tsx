import cx from "classnames";

import { LINGDAWORK_EMPTY_MASCOT_SRC } from "../../assets/mascot";
import styles from "./EmptyState.module.less";

interface LingDaWorkEmptyMascotProps {
  className?: string;
  /** Square edge in px; default 160. */
  size?: number;
}

/**
 * LingDaWork empty-state mascot image with shared sizing.
 * Use inside custom empty UIs or pass as ``EmptyState`` icon /
 * antd ``Empty`` ``image``.
 */
export function LingDaWorkEmptyMascot({
  className,
  size = 160,
}: LingDaWorkEmptyMascotProps) {
  return (
    <img
      src={LINGDAWORK_EMPTY_MASCOT_SRC}
      alt=""
      draggable={false}
      className={cx(styles.mascot, className)}
      style={size === 160 ? undefined : { width: size, height: size }}
    />
  );
}
