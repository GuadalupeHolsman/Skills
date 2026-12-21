import React from "react";
import { Composition } from "remotion";
import { Dare } from "./Dare";
import { FPS, TOTAL } from "./timeline";

export const Root: React.FC = () => (
  <Composition id="Dare" component={Dare} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
);
