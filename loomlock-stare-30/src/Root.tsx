import React from "react";
import { Composition } from "remotion";
import { Stare } from "./Stare";
import { FPS, TOTAL } from "./timeline";

export const Root: React.FC = () => (
  <Composition id="Stare" component={Stare} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
);
