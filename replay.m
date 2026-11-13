% Regenerate the cells of Table 7 of PMC6567326 (Sensors 2019, 19, 2222) that a seeded generator
% reproduces. Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word, as Octave expects); the
% first two draws are then 0.8147 and 0.9058, MATLAB's well-known first values.
%
% A claimed cell is fix(100*(lo + (hi-lo)*u(p)))/100 for one draw u(p) of the stream, where p is a
% stream position (0-based, as in replay.py). A segment is a run of consecutive table rows read
% from consecutive stream positions, ascending (step +1) or descending (step -1).

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(1500, 1);
printf('first draws: %.4f %.4f\n', u(1), u(2));

P = dlmread('table7_raw_voltages.csv', ',', 1, 1);   % 20 rows x (c1..c13, D); column k = c<k>

% column k, lo, hi
range = [ 2 -17.5 -13.5;  3 -7.8 -7.5;  4 -17.5 -13.5;  6 20.4 23.6;  7 20.4 23.6; ...
         10  23.4  28.6; 11 23.4 28.6; 12 23.4 28.6; 13 23.4 28.6];
% column k, first row, last row, stream position of the first row, step
seg = [ 2  4 11 1200  1;   2 12 20 1206  1; ...
        3  4  9 1226  1;   3 10 14 1225 -1; ...
        4  4  9 1247 -1;   4 11 13 1238 -1;   4 15 17 1234 -1; ...
        6  7 10 1423  1;   6 11 20 1425  1; ...
        7  4 12 1459 -1;   7 14 17 1449 -1; ...
       10  6 18 1357 -1; ...
       11  4 20 1320  1; ...
       12  4 10 1300  1;  12 11 19 1304  1; ...
       13  4 12 1280  1;  13 13 19 1293  1];
skip = [11 19; 12 12];     % cells inside the segments that do not equal their draw (not claimed)

claimed = 0; ok = 0;
for s = 1:size(seg, 1)
  k = seg(s, 1); lo = range(range(:, 1) == k, 2); hi = range(range(:, 1) == k, 3);
  for r = seg(s, 2):seg(s, 3)
    p = seg(s, 4) + seg(s, 5) * (r - seg(s, 2));
    g = lo + (hi - lo) * u(p + 1);
    if any(skip(:, 1) == k & skip(:, 2) == r)
      printf('not reproduced: c%d x%d published %.2f vs draw %d = %.4f\n', k, r, P(r, k), p, g);
      continue
    end
    claimed = claimed + 1;
    ok = ok + (fix(g * 100) == round(P(r, k) * 100));
  end
end
printf('\n%d of %d claimed cells reproduced in MATLAB/Octave.\n', ok, claimed);
