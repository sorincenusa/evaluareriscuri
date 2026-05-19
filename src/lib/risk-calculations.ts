export interface RiskDistribution {
  [level: number]: number;
}

export function calculateNGR(riskValues: number[]): number {
  if (!riskValues || riskValues.length === 0) return 0;

  const distribution: RiskDistribution = {};
  riskValues.forEach((val) => {
    distribution[val] = (distribution[val] || 0) + 1;
  });

  let numerator = 0;
  let denominator = 0;

  for (let level = 1; level <= 7; level++) {
    const count = distribution[level] || 0;
    numerator += count * Math.pow(level, 2);
    denominator += count * level;
  }

  if (denominator === 0) return 0;

  return Math.round((numerator / denominator) * 100) / 100;
}

export function interpretRiskLevel(ngr: number): string {
  if (ngr <= 2) return 'Risc acceptabil (Menținere în monitorizare)';
  if (ngr <= 4) return 'Risc mediu (Măsuri pe termen mediu)';
  return 'Risc ridicat (Măsuri urgente necesare)';
}
