"""A flat arm with any number of links in MuJoCo, and a scripted controller that reaches.

The controller asks for a tip velocity toward the target, turns it into joint speeds
through the arm's Jacobian (damped least squares) and drives the motors toward them, so
the same code drives arms of different shapes.
"""
import mujoco
import numpy as np

REACH, NEAR, STEPS, SUBSTEPS = 0.6, 0.03, 100, 10     # metres; 100 decisions of 20 ms
SPEED, SOFT, GRIP = 4.0, 0.05, 0.15     # approach rate, damping near singular poses, motor gain


def arm(links):
    length = REACH / links
    body, close = "", ""
    for i in range(links):
        body += (f'<body pos="{0 if i == 0 else length} 0 0"><joint name="j{i}" axis="0 0 1" damping="0.2" armature="0.01"/>'
                 f'<geom type="capsule" fromto="0 0 0 {length} 0 0" size="0.02" mass="{0.6 / links}" '
                 f'contype="0" conaffinity="0"/>')
        close += "</body>"
    motors = "".join(f'<motor joint="j{i}" gear="3" ctrllimited="true" ctrlrange="-1 1"/>' for i in range(links))
    return mujoco.MjModel.from_xml_string(
        f'<mujoco><option timestep="0.002" gravity="0 0 0"/><worldbody>{body}'
        f'<site name="tip" pos="{length} 0 0"/>{close}</worldbody><actuator>{motors}</actuator></mujoco>')


class Reach:
    def __init__(self, links):
        self.links = links
        self.model = arm(links)
        self.data = mujoco.MjData(self.model)
        self.jacobian = np.zeros((3, links))
        self.half = 0        # +1 or -1 keeps targets on that side of the base

    def reset(self, rng):
        mujoco.mj_resetData(self.model, self.data)
        self.data.qpos[:] = rng.uniform(-2.0, 2.0, self.links)
        radius, angle = REACH * np.sqrt(rng.uniform(0.09, 0.81)), rng.uniform(-np.pi, np.pi)
        self.target = radius * np.array([np.cos(angle), np.sin(angle)])
        if self.half:
            self.target[0] = abs(self.target[0]) * self.half
        mujoco.mj_forward(self.model, self.data)

    def tip(self):
        return self.data.site_xpos[0][:2]

    def observe(self):
        q = self.data.qpos
        return np.concatenate([np.sin(q), np.cos(q), self.data.qvel / 5, self.target, self.tip()]).astype(np.float32)

    def expert(self):
        mujoco.mj_jacSite(self.model, self.data, self.jacobian, None, 0)
        j = self.jacobian[:2]
        want = j.T @ np.linalg.solve(j @ j.T + SOFT ** 2 * np.eye(2), SPEED * (self.target - self.tip()))
        return np.clip(GRIP * (want - self.data.qvel), -1, 1).astype(np.float32)

    def step(self, action):
        self.data.ctrl[:] = np.clip(action, -1, 1)
        mujoco.mj_step(self.model, self.data, SUBSTEPS)
        mujoco.mj_forward(self.model, self.data)

    def reached(self):
        return np.linalg.norm(self.tip() - self.target) < NEAR
