export const title = "接近警告の小さなモデル";

export const state = (v) => {
  if (v.relayHasPlain) return "中継に平文がある";
  if (v.adminHasPos) return "管理者が位置を見られる";
  if (!v.trusted && v.lastHeard >= 0) return "他船を信頼できない";
  if (v.warning && v.crossed && v.relayCellA === 1) return "新セルで500m警告中";
  if (v.warning && v.rotated) return "鍵更新後の500m警告中";
  if (v.warning) return "500m警告中";
  if (v.crossed) return "セル境界を越えた";
  if (v.rotated) return "鍵を更新した";
  return "監視中";
};

export const step = (action) => {
  const labels = {
    Step: "1秒進めて送受信と判定をする",
    Done: "打ち切る",
  };
  return labels[action] ?? action;
};
