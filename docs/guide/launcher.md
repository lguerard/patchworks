# Web launcher

New to patchworks? Start with the [quick start](../quickstart.md).

A small web app that runs the [cluster workflow](snakemake.md) from a form:
it logs in over SSH, writes a valid config, starts the run and shows its
progress. It does nothing the command line cannot; it is for people who do
not live in a terminal, and it never starts a run with a typo in a key.

## Set up once per cluster

1. Install the workflow on the cluster ([Set up](snakemake.md#1-set-up)) and
   adapt `workflow/profile/slurm/config.yaml`. The launcher installs nothing.
2. Pin the cluster's host key in `workflow/launcher/clusters.yaml`, so the
   app refuses to log in (with a password or a key) anywhere else; a host
   already in your `~/.ssh/known_hosts` is accepted too:

    ```bash
    ssh-keyscan login.example.org | ssh-keygen -lf -
    ```

    ```yaml
    mycluster:
      host: login.example.org
      host_key_fingerprints: ["SHA256:abc…"]
      workflow_dir_hint: /home/<user>/patchworks/workflow
      setup_cmd: 'eval "$(pixi shell-hook)"'   # must put snakemake, patchworks, sbatch on PATH
      controller_time: "3-00:00:00"
    ```

3. Start it, on your machine or an internal server:

    ```bash
    cd patchworks/workflow/launcher
    pixi run start            # http://localhost:8501
    ```

    The launcher has its own small [pixi](https://pixi.sh) workspace, which
    works on Linux, macOS and Windows. Without pixi:
    `pip install -r requirements.txt && streamlit run app.py`
    (Streamlit 1.65 or later).

!!! warning
    The form takes real cluster passwords, and with *SSH key* it logs in
    with the keys of the account it runs under. Never host it publicly.

Reloading the page (F5) keeps you connected: the connection stays open in
the launcher, found again by a token in the page's address (`?pw=…`), from
the same computer and for up to 8 hours unused. Do not share that address
while connected; **Disconnect** closes it.

## Use it

1. **Connect**, in the sidebar: pick the cluster (a preset from
    `clusters.yaml`, or *Custom*), then *log in with*:

    - **Password**: your username and cluster password, typed at each
      log-in and never stored;
    - **SSH key**: the keys `ssh` itself uses (`~/.ssh/id_*`, or your SSH
      agent), with the key's passphrase if it has one and no agent holds
      it. If `ssh` reaches the cluster without a password, so does the
      launcher: it then connects by itself when it starts and after a
      dropped connection (not after **Disconnect**).

    The host, username, way of logging in and workflow folder are
    remembered on your computer (`~/.config/patchworks/launcher.yaml`); a
    password never is. Then choose the workflow folder
    (`~/patchworks/workflow` is found by itself). Every path field has a
    folder button that browses the cluster, so you can pick the image, the
    work_dir or a PSF instead of typing it. A folder of single-plane TIFFs
    is picked with *Use this folder's TIFFs as one image*, which also
    guesses its `sequence_pattern` from the file names.

    This *Cluster & SSH* drawer starts folded once you are connected with a
    workflow folder chosen; the arrow at the top left opens it. The bar at the top of the page keeps the essentials: the
    image, the free CPUs of the GPU partitions, how many of your launched
    runs are active (running or waiting in the queue), the connection, and
    **Inspect YAML**, every config file the form would upload, as it is now.
2. **1 · Configure**: start from a template or a past run's config if you
   like (*Save as template* keeps the settings for the next image), then one
   segmentation, or several with the relations between them
   (the form of a [multi config](snakemake.md#several-segmentations-and-their-relations)).
   Settings mean the same as in the [config](snakemake.md#2-configure). The
   form validates as you type and shows the configs it will upload.
   **Lab recipes** fill the form in one click for a usual case (organoid
   cilia and cells, PlantSeg membranes, fast 2-D nuclei, DoG puncta) and
   keep your image and work_dir. Under *Image*,
   [**See the channels**](#see-the-channels) shows the converted image.
3. **2 · Plan & launch**: the pixi **environment** is chosen from the config
   (`plantseg` for PlantSeg, `cuda12` for GPU steps). **Cluster resources**
   shows what each step asks SLURM for, lets you change it for one run, and
   checks it against the cluster and your account as you change it.
   **Auto-fix QOS** switches each step whose QOS would be refused, or is
   too short for its runtime, to the shortest one that fits.
   **Check and plan** runs [`pixi run check`](snakemake.md#3-run) on the
   cluster: every problem the run would hit and, once the image is
   converted (*Convert only*), tiles, GPU jobs and the size of the
   result, with a map of the tiles that hold signal, per segmentation:
   the image seen from above, a cell green when at least one of the tiles
   it stands for is segmented (a large grid is grouped into at most 32
   cells a side). *Try it on a GPU* runs a short SLURM job that draws one
   segmented tile per segmentation, to judge the settings by, and adds the
   hours (it shows in **3 · Jobs**). It also
   says what Launch will do to each segmentation: segment it, continue it
   (jobs done so far), leave it (finished), or tile it again because a
   setting that decides its tiles changed since they were made
   (which one, from what to what, and how many GPU jobs that redoes). A
   finished segmentation is never redone by itself: when its settings
   changed since, the check says so, and deleting its folder in work_dir
   redoes it. Under **Launch**, pick the *run mode*: *Dry run* first
   (its button says **Dry run**), then *Submit — controller as a SLURM job*
   and **Launch**. The controller runs as a small SLURM job (or, with
   *Submit — controller on the login node*, there), so you can close the
   browser; *Change the controller job* sets its time, memory, partition,
   QOS and account. Launching the same settings again resumes.
4. **3 · Jobs**: every launch, from any browser: click one of the latest
   runs' cards, or pick any run in the *job* list. Its state, progress per
   segmentation, then the results (object counts, seam report, relation
   workbooks to download); **Stop**, **Unlock** after a killed run,
   **Relaunch**, **Cancel jobs** for its SLURM jobs. **View in
   Neuroglancer** serves the store from the cluster
   (a SLURM job of 6 h, 1 day or 1 week, its QOS picked to allow it; or
   the login node) and tunnels it to the computer the launcher runs on,
   over an SSH connection of the tunnel's own (the same log-in, opened
   again if it drops, so viewing never slows or breaks the launcher's).
   The link opens Neuroglancer from the server itself, at the tunnel's
   port: nothing copied, no browser setting needed. A server whose time
   is up says so, with **Start again**. **Stop** ends the server and the
   tunnel. The single xy panel is the fast view: side views read every
   plane of their strip.

### See the channels

Once the image is converted (*Convert only*), **Show** draws each channel
and gives the voxel size, to pick the channels and a diameter by:

- *z shown*: the maximum over z (*MIP*), or *One z plane*: pick the plane,
  then **Show this plane**. A workflow on the cluster too old for it shows
  the maximum only, and says so.
- *zoom* and the two position sliders, then **Show this region**: that
  region alone, from the pyramid level that draws it in full detail, at the
  z chosen above.
- *Composite fluorescence view* blends the channels in false color. On the
  zoom, the *Calibrated ruler* draws the Cellpose diameter (blue circle),
  the tile overlap around it (red circle, unless `overlap` is `auto`)
  and a scale bar. Both sizes are in pixels of the *level* segmented. With several segmentations, *ruler for* picks
  whose diameter and overlap.

### When a run fails

*3 · Jobs* sums up what went wrong above the failed steps' logs:

- **Out of memory.** A step that SLURM ended for its memory is listed with
  what ran out, what its retry got, and what to ask for next time. **Apply
  recommended memory to Cluster resources** puts that in *2 · Plan &
  launch*, for the launches from this page: it never lowers a larger value
  you set, stays with this cluster and profile, and **Undo** takes it back.
  **Relaunch** repeats the run's own command, with the memory it had:
  launch from *2 · Plan & launch* to use the new one (it resumes too).
  Every step of the run counts, not only those in the table. In a run with
  very many retries, each refresh reads the logs of 60 more, and the page
  says how many are left.
- **Directory locked.** After a killed run, **Unlock & Relaunch** does
  both.
- **Load config into 1 · Configure** puts the run's settings back in the
  form.

### Simple or Advanced

A switch at the top of *1 · Configure* sets how
much of the form shows. *Simple*, the default, keeps what a first run
needs (image, work_dir, label name, channel, the method and its main
settings) and hides the tuning settings that are automatic or off by
default: *Conversion*, *Tiling*, each segmentation's `overlap`,
`cellpose.gpu`, extra Cellpose kwargs and `normalize`, the PlantSeg and
watershed `foreground` and more settings, DoG on the GPU, *Stitching across
tiles*, the zip and relate SLURM jobs, *Merge and label pyramid*, *Object
table* and *Notifications*. Hidden settings keep their values and are
written to the config as they are: the config is the same in both modes,
and switching back and forth loses nothing. A hidden setting that is not at
its default (from a template, a past run, or set in Advanced) is shown
anyway, and a note under the switch names it. *Advanced* shows every
setting.

Every run ends by zipping the store into one `image.zarr.zip`, unless
*zip the results* is off.

Sharding and `cellpose.do_3D` are on by default: turn `do_3D` off for a
2-D image.

The configs it writes (`config/launcher_*/`) are ordinary workflow
configs you can also run from a terminal, the `multi.yaml` with
`run_multi.py`.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| host key matches no pinned fingerprint / no pinned fingerprint | Check `host_key_fingerprints` with your admins. |
| Login fails with the right password | The cluster wants a key: log in with *SSH key*. A second factor (2FA, keyboard-interactive) is not supported. |
| `snakemake` or `sbatch` not found | Fix the environment setup line; test it with `cd <dir> && <setup> && which snakemake sbatch`. |
| Check and plan: not converted yet, no plan | Planning reads the converted image: launch *Convert only*, wait for it to finish, and check again. |
| `Directory cannot be locked` | Released by itself at the next launch once the killed run's jobs have left the queue; otherwise **Unlock** it in **3 · Jobs**, then **Relaunch**. |
| A job never starts, empty log | Its runtime is over the QOS's or the partition's limit: fix what **Cluster resources** flags in *Plan & launch*; **3 · Jobs** says it too for a job stuck in the queue. |
| `needs 'plantseg'` / `needs 'cupy'` | The run starts in the wrong pixi environment: pick the one *Environment* suggests. |
| A step runs out of memory | **Apply recommended memory** in **3 · Jobs**, then **Launch** again (see [when a run fails](#when-a-run-fails)). |
| `the workflow on the cluster does not know --z-slice` | The cluster's clone is older than the launcher: *Update it* in the sidebar. |
| Job `DONE` at once | The controller failed at startup; its log in **3 · Jobs** says why. |
