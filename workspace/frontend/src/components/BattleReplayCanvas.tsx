import { useEffect, useRef, useCallback } from "react";
import type { BattleDetail } from "../lib/types";

// ── Types ────────────────────────────────────────────────────────

interface Vec2 { x: number; y: number; }

interface Pose {
  head: Vec2;
  neck: Vec2;
  lShoulder: Vec2; rShoulder: Vec2;
  lElbow: Vec2; rElbow: Vec2;
  lHand: Vec2; rHand: Vec2;
  hip: Vec2;
  lKnee: Vec2; rKnee: Vec2;
  lFoot: Vec2; rFoot: Vec2;
}

type StickFigure = Record<keyof Pose, Vec2>;

interface FloatingText {
  x: number; y: number;
  text: string; color: string;
  life: number; maxLife: number;
}

interface ParticleEffect {
  x: number; y: number;
  vx: number; vy: number;
  life: number; color: string;
  size: number;
}

// ── Pose Definitions ─────────────────────────────────────────────

function idlePose(): StickFigure {
  return {
    head: { x: 0, y: -48 },
    neck: { x: 0, y: -40 },
    lShoulder: { x: -8, y: -38 }, rShoulder: { x: 8, y: -38 },
    lElbow: { x: -14, y: -26 }, rElbow: { x: 14, y: -26 },
    lHand: { x: -10, y: -16 }, rHand: { x: 10, y: -16 },
    hip: { x: 0, y: -10 },
    lKnee: { x: -8, y: 2 }, rKnee: { x: 8, y: 2 },
    lFoot: { x: -10, y: 14 }, rFoot: { x: 10, y: 14 },
  };
}

function blockPose(): StickFigure {
  const p = idlePose();
  p.lHand = { x: -4, y: -44 };
  p.rHand = { x: 4, y: -44 };
  p.lElbow = { x: -6, y: -36 };
  p.rElbow = { x: 6, y: -36 };
  return p;
}

function dodgePose(): StickFigure {
  const p = idlePose();
  p.head = { x: -8, y: -44 };
  p.neck = { x: -6, y: -36 };
  p.hip = { x: -4, y: -6 };
  p.lShoulder = { x: -14, y: -34 };
  p.rShoulder = { x: 2, y: -34 };
  p.lElbow = { x: -20, y: -24 };
  p.rElbow = { x: 6, y: -24 };
  p.lHand = { x: -16, y: -14 };
  p.rHand = { x: 10, y: -14 };
  p.lFoot = { x: -16, y: 14 };
  p.rFoot = { x: 4, y: 14 };
  return p;
}

function jabPose(): StickFigure {
  const p = idlePose();
  p.rHand = { x: 28, y: -36 };
  p.rElbow = { x: 18, y: -37 };
  p.rShoulder = { x: 10, y: -38 };
  p.lHand = { x: -6, y: -42 };
  p.lElbow = { x: -10, y: -34 };
  p.head = { x: 2, y: -48 };
  p.neck = { x: 1, y: -40 };
  return p;
}

function crossPose(): StickFigure {
  const p = idlePose();
  p.rHand = { x: 32, y: -36 };
  p.rElbow = { x: 22, y: -36 };
  p.rShoulder = { x: 12, y: -38 };
  p.lHand = { x: -6, y: -42 };
  p.lElbow = { x: -10, y: -34 };
  p.head = { x: 4, y: -48 };
  p.neck = { x: 3, y: -40 };
  p.hip = { x: 2, y: -10 };
  p.lKnee = { x: -6, y: 2 };
  p.rKnee = { x: 12, y: 4 };
  p.rFoot = { x: 14, y: 14 };
  return p;
}

function hookPose(): StickFigure {
  const p = idlePose();
  p.rHand = { x: 24, y: -44 };
  p.rElbow = { x: 20, y: -38 };
  p.rShoulder = { x: 12, y: -38 };
  p.head = { x: 3, y: -48 };
  p.neck = { x: 2, y: -40 };
  p.hip = { x: 2, y: -10 };
  return p;
}

function uppercutPose(): StickFigure {
  const p = idlePose();
  p.rHand = { x: 16, y: -54 };
  p.rElbow = { x: 14, y: -38 };
  p.rShoulder = { x: 10, y: -38 };
  p.head = { x: 2, y: -50 };
  p.neck = { x: 1, y: -42 };
  p.hip = { x: 1, y: -12 };
  p.lKnee = { x: -6, y: 0 };
  p.rKnee = { x: 10, y: 0 };
  return p;
}

function lowKickPose(): StickFigure {
  const p = idlePose();
  p.rKnee = { x: 18, y: 0 };
  p.rFoot = { x: 30, y: 4 };
  p.rHand = { x: 14, y: -30 };
  p.rElbow = { x: 14, y: -28 };
  p.lHand = { x: -12, y: -30 };
  p.lElbow = { x: -14, y: -28 };
  p.head = { x: -2, y: -48 };
  p.neck = { x: -1, y: -40 };
  p.hip = { x: 0, y: -10 };
  return p;
}

function highKickPose(): StickFigure {
  const p = idlePose();
  p.rKnee = { x: 20, y: -8 };
  p.rFoot = { x: 32, y: -20 };
  p.rHand = { x: 14, y: -30 };
  p.rElbow = { x: 14, y: -28 };
  p.lHand = { x: -12, y: -30 };
  p.lElbow = { x: -14, y: -28 };
  p.head = { x: -4, y: -46 };
  p.neck = { x: -2, y: -38 };
  p.hip = { x: -2, y: -8 };
  p.lFoot = { x: -12, y: 14 };
  return p;
}

function recoverPose(): StickFigure {
  const p = idlePose();
  p.lHand = { x: -8, y: -50 };
  p.rHand = { x: 8, y: -50 };
  p.lElbow = { x: -12, y: -42 };
  p.rElbow = { x: 12, y: -42 };
  p.head = { x: 0, y: -52 };
  p.neck = { x: 0, y: -44 };
  return p;
}

function hitReactPose(): StickFigure {
  const p = idlePose();
  p.head = { x: -6, y: -46 };
  p.neck = { x: -4, y: -38 };
  p.hip = { x: -2, y: -8 };
  p.lHand = { x: -14, y: -20 };
  p.rHand = { x: 16, y: -12 };
  p.lElbow = { x: -16, y: -28 };
  p.rElbow = { x: 16, y: -22 };
  return p;
}

function missPose(): StickFigure {
  const p = idlePose();
  p.head = { x: -3, y: -48 };
  return p;
}

function getPoseForAction(action: string, result: string): { attacker: StickFigure; defender: StickFigure } {
  const idle = idlePose();
  const block = blockPose();
  const dodge = dodgePose();
  const hitReact = hitReactPose();
  const missReact = missPose();

  const attackerMap: Record<string, () => StickFigure> = {
    jab: jabPose, cross: crossPose, hook: hookPose, uppercut: uppercutPose,
    low_kick: lowKickPose, high_kick: highKickPose, recover: recoverPose,
    block: () => block, dodge: () => dodge,
  };

  const attackerFn = attackerMap[action] ?? (() => idle);
  const attacker = attackerFn();

  let defender: StickFigure;
  if (result === "hit" || result === "forced_recovery") {
    defender = hitReact;
  } else if (result === "dodged") {
    defender = dodge;
  } else if (result === "blocked") {
    defender = block;
  } else {
    defender = missReact;
  }

  return { attacker, defender };
}

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

function lerpPose(a: StickFigure, b: StickFigure, t: number): StickFigure {
  const result = {} as StickFigure;
  for (const key of Object.keys(a) as (keyof Pose)[]) {
    result[key] = { x: lerp(a[key].x, b[key].x, t), y: lerp(a[key].y, b[key].y, t) };
  }
  return result;
}

// ── Drawing ──────────────────────────────────────────────────────

function drawStickFigure(
  ctx: CanvasRenderingContext2D,
  pose: StickFigure,
  x: number, y: number,
  color: string,
  facingRight: boolean,
  alpha: number,
) {
  ctx.save();
  ctx.translate(x, y);
  ctx.globalAlpha = alpha;
  ctx.strokeStyle = color;
  ctx.lineWidth = 3;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";

  const flip = facingRight ? 1 : -1;
  const flipX = (v: Vec2) => ({ x: v.x * flip, y: v.y });

  const head = flipX(pose.head);
  const neck = flipX(pose.neck);
  const lShoulder = flipX(pose.lShoulder);
  const rShoulder = flipX(pose.rShoulder);
  const lElbow = flipX(pose.lElbow);
  const rElbow = flipX(pose.rElbow);
  const lHand = flipX(pose.lHand);
  const rHand = flipX(pose.rHand);
  const hip = flipX(pose.hip);
  const lKnee = flipX(pose.lKnee);
  const rKnee = flipX(pose.rKnee);
  const lFoot = flipX(pose.lFoot);
  const rFoot = flipX(pose.rFoot);

  // Body (neck to hip)
  drawLine(ctx, neck, hip);

  // Head
  ctx.beginPath();
  ctx.arc(head.x, head.y, 6, 0, Math.PI * 2);
  ctx.fillStyle = color;
  ctx.fill();
  ctx.stroke();

  // Arms
  drawLine(ctx, lShoulder, lElbow);
  drawLine(ctx, lElbow, lHand);
  drawLine(ctx, rShoulder, rElbow);
  drawLine(ctx, rElbow, rHand);

  // Legs
  drawLine(ctx, hip, lKnee);
  drawLine(ctx, lKnee, lFoot);
  drawLine(ctx, hip, rKnee);
  drawLine(ctx, rKnee, rFoot);

  ctx.restore();
}

function drawLine(ctx: CanvasRenderingContext2D, a: Vec2, b: Vec2) {
  ctx.beginPath();
  ctx.moveTo(a.x, a.y);
  ctx.lineTo(b.x, b.y);
  ctx.stroke();
}

function drawHPBar(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, hp: number, maxHp: number, color: string) {
  const pct = Math.max(0, hp / maxHp);
  ctx.fillStyle = "#333";
  ctx.fillRect(x, y, w, 8);
  ctx.fillStyle = color;
  ctx.fillRect(x, y, w * pct, 8);
  ctx.strokeStyle = "#000";
  ctx.lineWidth = 1;
  ctx.strokeRect(x, y, w, 8);
}

function drawStaminaBar(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, stamina: number, maxStamina: number) {
  const pct = Math.max(0, stamina / maxStamina);
  ctx.fillStyle = "#333";
  ctx.fillRect(x, y, w, 4);
  ctx.fillStyle = "#ffc107";
  ctx.fillRect(x, y, w * pct, 4);
}

function drawFloatingText(ctx: CanvasRenderingContext2D, ft: FloatingText) {
  const alpha = Math.max(0, ft.life / ft.maxLife);
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.font = "bold 14px system-ui";
  ctx.fillStyle = ft.color;
  ctx.textAlign = "center";
  ctx.fillText(ft.text, ft.x, ft.y);
  ctx.restore();
}

function drawParticles(ctx: CanvasRenderingContext2D, particles: ParticleEffect[]) {
  for (const p of particles) {
    const alpha = Math.max(0, p.life / 20);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.fillStyle = p.color;
    ctx.fillRect(p.x - p.size / 2, p.y - p.size / 2, p.size, p.size);
    ctx.restore();
  }
}

function drawBackground(ctx: CanvasRenderingContext2D, w: number, h: number) {
  // Floor
  ctx.fillStyle = "#1a1a2e";
  ctx.fillRect(0, 0, w, h);

  // Ground line
  const groundY = h - 50;
  ctx.strokeStyle = "#333";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(40, groundY);
  ctx.lineTo(w - 40, groundY);
  ctx.stroke();

  // Grid lines
  ctx.strokeStyle = "#222";
  ctx.lineWidth = 1;
  for (let x = 80; x < w - 40; x += 80) {
    ctx.beginPath();
    ctx.moveTo(x, groundY + 1);
    ctx.lineTo(x, h);
    ctx.stroke();
  }
}

// ── Particles ────────────────────────────────────────────────────

function spawnHitParticles(x: number, y: number): ParticleEffect[] {
  const particles: ParticleEffect[] = [];
  for (let i = 0; i < 6; i++) {
    particles.push({
      x, y,
      vx: (Math.random() - 0.5) * 6,
      vy: (Math.random() - 0.5) * 6,
      life: 15 + Math.random() * 10,
      color: Math.random() > 0.5 ? "#ff4444" : "#ffaa00",
      size: 2 + Math.random() * 3,
    });
  }
  return particles;
}

function spawnBlockParticles(x: number, y: number): ParticleEffect[] {
  const particles: ParticleEffect[] = [];
  for (let i = 0; i < 3; i++) {
    particles.push({
      x, y,
      vx: (Math.random() - 0.5) * 3,
      vy: -Math.random() * 3,
      life: 10 + Math.random() * 5,
      color: "#aaaaff",
      size: 2 + Math.random() * 2,
    });
  }
  return particles;
}

// ── Result Colors ────────────────────────────────────────────────

function resultColor(result: string): string {
  switch (result) {
    case "hit": return "#ff4444";
    case "miss": return "#888";
    case "blocked": return "#4488ff";
    case "dodged": return "#44ccff";
    case "recover": return "#44ff88";
    case "forced_recovery": return "#ff8844";
    default: return "#fff";
  }
}

// ── Main Component ───────────────────────────────────────────────

interface Props {
  battle: BattleDetail;
  eventIndex: number;
  speed: number;
}

export default function BattleReplayCanvas({ battle, eventIndex }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animFrameRef = useRef<number>(0);

  // Animation state
  const currentPoseA = useRef<StickFigure>(idlePose());
  const currentPoseB = useRef<StickFigure>(idlePose());
  const floatingTexts = useRef<FloatingText[]>([]);
  const particles = useRef<ParticleEffect[]>([]);
  const prevEventIndex = useRef(-1);
  const flashA = useRef(0);
  const flashB = useRef(0);

  const events = battle.events;

  const getStateFor = useCallback((fighterStrId: string) => {
    let hp = 100;
    let stamina = 25;
    for (let i = 0; i <= eventIndex && i < events.length; i++) {
      const evt = events[i];
      if (evt && evt.fighter_id === fighterStrId) {
        hp = evt.hp_after;
        stamina = evt.stamina_after;
      }
    }
    return { hp, stamina };
  }, [eventIndex, events]);

  const getInitState = useCallback((fighterStrId: string) => {
    const first = events.find((e) => e.fighter_id === fighterStrId);
    return {
      hp: first?.hp_before ?? 100,
      stamina: first?.stamina_before ?? 25,
      maxHp: 100 + battle.final_hp_a, // approximate
      maxStamina: first?.stamina_before ?? 25,
    };
  }, [events, battle]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    ctx.scale(dpr, dpr);

    const W = rect.width;
    const H = rect.height;
    const groundY = H - 50;
    const figAX = W * 0.3;
    const figBX = W * 0.7;
    const figY = groundY;

    // Process new event
    if (eventIndex !== prevEventIndex.current && eventIndex >= 0 && eventIndex < events.length) {
      prevEventIndex.current = eventIndex;
      const evt = events[eventIndex];
      if (!evt) return;
      const isA = evt.fighter_id === String(battle.fighter_a_id);
      const { attacker, defender } = getPoseForAction(evt.actual_action, evt.result);

      if (isA) {
        currentPoseA.current = attacker;
        currentPoseB.current = defender;
      } else {
        currentPoseB.current = attacker;
        currentPoseA.current = defender;
      }

      // Floating text
      const targetX = isA ? figBX : figAX;
      const attackerX = isA ? figAX : figBX;
      const textX = (attackerX + targetX) / 2;
      const textY = figY - 80;

      if (evt.result === "hit" || evt.result === "forced_recovery") {
        const dmg = evt.final_damage.toFixed(0);
        floatingTexts.current.push({
          x: textX + (Math.random() - 0.5) * 20,
          y: textY,
          text: `-${dmg}`,
          color: resultColor(evt.result),
          life: 40, maxLife: 40,
        });
        particles.current.push(...spawnHitParticles(targetX, figY - 30));
        if (isA) flashB.current = 12;
        else flashA.current = 12;
      } else if (evt.result === "blocked") {
        floatingTexts.current.push({
          x: textX, y: textY,
          text: "BLOCKED",
          color: resultColor(evt.result),
          life: 30, maxLife: 30,
        });
        particles.current.push(...spawnBlockParticles(targetX, figY - 40));
      } else if (evt.result === "dodged") {
        floatingTexts.current.push({
          x: textX, y: textY,
          text: "DODGED",
          color: resultColor(evt.result),
          life: 30, maxLife: 30,
        });
      } else if (evt.result === "miss") {
        floatingTexts.current.push({
          x: textX, y: textY,
          text: "MISS",
          color: resultColor(evt.result),
          life: 25, maxLife: 25,
        });
      } else if (evt.result === "recover") {
        floatingTexts.current.push({
          x: attackerX, y: textY,
          text: "+5 STA",
          color: resultColor(evt.result),
          life: 25, maxLife: 25,
        });
      }
    }

    // Update floating texts
    floatingTexts.current = floatingTexts.current.filter((ft) => {
      ft.life--;
      ft.y -= 1;
      return ft.life > 0;
    });

    // Update particles
    particles.current = particles.current.filter((p) => {
      p.life--;
      p.x += p.vx;
      p.y += p.vy;
      p.vy += 0.1;
      return p.life > 0;
    });

    // Decay flashes
    if (flashA.current > 0) flashA.current--;
    if (flashB.current > 0) flashB.current--;

    // Transition poses back to idle
    currentPoseA.current = lerpPose(currentPoseA.current, idlePose(), 0.15);
    currentPoseB.current = lerpPose(currentPoseB.current, idlePose(), 0.15);

    // Get states
    const idA = String(battle.fighter_a_id);
    const idB = String(battle.fighter_b_id);
    const initA = getInitState(idA);
    const initB = getInitState(idB);
    const stateA = getStateFor(idA);
    const stateB = getStateFor(idB);

    // ── Draw ──
    ctx.clearRect(0, 0, W, H);
    drawBackground(ctx, W, H);

    // Fighter A (left, blue)
    const colorA = flashA.current > 0 ? "#ff6666" : "#4da6ff";
    drawStickFigure(ctx, currentPoseA.current, figAX, figY, colorA, true, 1);

    // Fighter B (right, red)
    const colorB = flashB.current > 0 ? "#ff6666" : "#ff4d4d";
    drawStickFigure(ctx, currentPoseB.current, figBX, figY, colorB, false, 1);

    // Names
    ctx.font = "bold 13px system-ui";
    ctx.textAlign = "center";
    ctx.fillStyle = "#4da6ff";
    ctx.fillText(battle.fighter_a_name, figAX, figY - 60);
    ctx.fillStyle = "#ff4d4d";
    ctx.fillText(battle.fighter_b_name, figBX, figY - 60);

    // HP bars
    drawHPBar(ctx, figAX - 30, figY - 54, 60, stateA.hp, initA.hp, "#28a745");
    drawStaminaBar(ctx, figAX - 30, figY - 44, 60, stateA.stamina, initA.stamina);
    drawHPBar(ctx, figBX - 30, figY - 54, 60, stateB.hp, initB.hp, "#28a745");
    drawStaminaBar(ctx, figBX - 30, figY - 44, 60, stateB.stamina, initB.stamina);

    // HP text
    ctx.font = "10px system-ui";
    ctx.fillStyle = "#ccc";
    ctx.textAlign = "center";
    ctx.fillText(`${stateA.hp.toFixed(0)}`, figAX, figY - 56);
    ctx.fillText(`${stateB.hp.toFixed(0)}`, figBX, figY - 56);

    // Last action labels
    let lastA = "", lastB = "";
    for (let i = eventIndex; i >= 0; i--) {
      const e = events[i];
      if (!e) break;
      if (e.fighter_id === idA && !lastA) lastA = e.actual_action;
      if (e.fighter_id === idB && !lastB) lastB = e.actual_action;
    }
    if (lastA) {
      ctx.font = "11px system-ui";
      ctx.fillStyle = "#88aacc";
      ctx.fillText(lastA.replace("_", " "), figAX, figY + 28);
    }
    if (lastB) {
      ctx.font = "11px system-ui";
      ctx.fillStyle = "#cc8888";
      ctx.fillText(lastB.replace("_", " "), figBX, figY + 28);
    }

    // Floating texts
    for (const ft of floatingTexts.current) {
      drawFloatingText(ctx, ft);
    }

    // Particles
    drawParticles(ctx, particles.current);

    // Winner banner
    if (eventIndex >= events.length - 1 && battle.winner_name) {
      ctx.save();
      ctx.fillStyle = "rgba(0,0,0,0.5)";
      ctx.fillRect(W / 2 - 120, 10, 240, 36);
      ctx.font = "bold 16px system-ui";
      ctx.fillStyle = "#ffd700";
      ctx.textAlign = "center";
      ctx.fillText(`Winner: ${battle.winner_name}`, W / 2, 34);
      ctx.restore();
    }

    animFrameRef.current = requestAnimationFrame(() => {});
  }, [eventIndex, battle, events, getStateFor, getInitState]);

  // Handle resize
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const observer = new ResizeObserver(() => {
      const c = canvas;
      const ctx = c.getContext("2d");
      if (!ctx) return;
      const dpr = window.devicePixelRatio || 1;
      const rect = c.getBoundingClientRect();
      c.width = rect.width * dpr;
      c.height = rect.height * dpr;
      ctx.scale(dpr, dpr);
    });
    observer.observe(canvas);
    return () => observer.disconnect();
  }, []);

  return (
    <canvas
      ref={canvasRef}
      style={{
        width: "100%",
        height: 300,
        borderRadius: 8,
        border: "1px solid #333",
        display: "block",
      }}
    />
  );
}
