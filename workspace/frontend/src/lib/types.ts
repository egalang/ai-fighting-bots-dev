export interface Fighter {
  id: number;
  owner_id: number;
  name: string;
  description: string;
  status: string;
  power: number;
  speed: number;
  stamina: number;
  toughness: number;
  accuracy: number;
  agility: number;
  max_hp: number;
  rating: number;
  wins: number;
  losses: number;
}

export interface BattleEvent {
  seed: number;
  sequence: number;
  timestamp: number;
  fighter_id: string;
  target_id: string;
  requested_action: string;
  actual_action: string;
  action_cost: number;
  execution_time: number;
  hp_before: number;
  hp_after: number;
  stamina_before: number;
  stamina_after: number;
  result: string;
  base_damage: number;
  power_modifier: number;
  toughness_modifier: number;
  final_damage: number;
  reason: string;
}

export interface Battle {
  id: number;
  fighter_a_id: number;
  fighter_b_id: number;
  winner_id: number | null;
  loser_id: number | null;
  seed: number;
  status: string;
  ending_reason: string;
  duration: number;
  final_hp_a: number;
  final_hp_b: number;
  final_stamina_a: number;
  final_stamina_b: number;
  event_count: number;
  rating_change_a: number;
  created_at: string;
  fighter_a_name: string;
  fighter_b_name: string;
  winner_name: string | null;
}

export interface BattleDetail extends Battle {
  events: BattleEvent[];
}

export interface PublishedFighterList {
  fighters: Fighter[];
  total: number;
}

export interface FighterProfile extends Fighter {
  battle_count: number;
  recent_battles: Battle[];
}

export interface LeaderboardEntry {
  rank: number;
  fighter_id: number;
  name: string;
  rating: number;
  wins: number;
  losses: number;
  max_hp: number;
  power: number;
  speed: number;
  stamina: number;
  toughness: number;
  accuracy: number;
  agility: number;
}

export interface LeaderboardResponse {
  entries: LeaderboardEntry[];
  total: number;
}

export interface RatingHistoryEntry {
  battle_id: number;
  opponent_name: string;
  result: string;
  rating_before: number;
  rating_after: number;
  rating_change: number;
  created_at: string;
}

export interface RatingHistoryResponse {
  fighter_id: number;
  fighter_name: string;
  current_rating: number;
  history: RatingHistoryEntry[];
}
