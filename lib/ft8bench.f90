program ft8bench
! Bench di misura per il decoder FT8 di JTDX: decodifica uno o piu' file WAV
! (12 kHz, 16 bit mono, 15 s) chiamando direttamente multimode_decoder().
!   ft8bench [-c cycles] [-s sens] [-d depth] [-f nfqso] file1.wav [file2.wav ...]
  use prog_args
  use, intrinsic :: iso_c_binding
  use FFTW3
  use ft8_mod1, only : dd8
  include 'jt9com.f90'

  type(params_block) :: p
  integer(C_INT) :: iret
  integer*2 :: iw(180000)
  character(len=512) :: arg, fname
  integer :: i, nargs, k, ios, ncyc, nsens, ndep, nfq, nblocks, nlastsam
  character(len=12) :: mc

  ncyc=1; nsens=1; ndep=3; nfq=1500
  nargs=command_argument_count()
  k=1
  iret=fftwf_init_threads()
  call fftwf_plan_with_nthreads(1)
  data_dir='.'; temp_dir='.'; exe_dir='.'; share_dir='.'
  do while (k.le.nargs)
     call get_command_argument(k,arg)
     select case (trim(arg))
     case ('-c'); k=k+1; call get_command_argument(k,arg); read(arg,*) ncyc
     case ('-s'); k=k+1; call get_command_argument(k,arg); read(arg,*) nsens
     case ('-d'); k=k+1; call get_command_argument(k,arg); read(arg,*) ndep
     case ('-f'); k=k+1; call get_command_argument(k,arg); read(arg,*) nfq
     case default
        fname=trim(arg)
        open(10,file=trim(fname),access='stream',form='unformatted',status='old',iostat=ios)
        if(ios.ne.0) then; print*,'cannot open ',trim(fname); k=k+1; cycle; endif
        iw=0
        read(10,pos=45,iostat=ios) iw
        close(10)
        print '(a,a)','#FILE ',trim(fname)
        nblocks=49; nlastsam=nblocks*3456
        dd8=0.
        dd8(1:nlastsam)=real(iw(1:nlastsam))
        p%mycall=' '; p%mybcall=' '; p%hiscall=' '; p%hisbcall=' '; p%hisgrid=' '
        mc='IU2VUN'
        do i=1,len_trim(mc); p%mycall(i)=mc(i:i); p%mybcall(i)=mc(i:i); enddo
        p%listutc=0; p%napwid=5; p%nQSOProgress=0; p%nftx=1500; p%nutc=0; p%ntrperiod=15
        p%nfqso=nfq; p%npts8=nlastsam/8; p%nfa=200; p%nfsplit=2700; p%nfb=4000; p%ntol=20
        p%kin=nlastsam; p%nzhsym=nblocks; p%ndepth=ndep; p%ncandthin=100; p%ndtcenter=0
        p%nft8cycles=ncyc; p%nft8swlcycles=1; p%ntxmode=8; p%nmode=8; p%nlist=0
        p%nranera=3; p%ntrials10=1; p%ntrialsrxf10=1; p%naggressive=1; p%nharmonicsdepth=0
        p%ntopfreq65=2700; p%nprepass=4; p%nsdecatt=1; p%nlasttx=0; p%ndelay=0; p%nmt=1
        p%nft8rxfsens=1; p%nft4depth=3; p%nsecbandchanged=0
        p%ndiskdat=.true.; p%newdat=.true.; p%nagain=.false.; p%nagainfil=.false.
        p%nswl=.false.; p%nfilter=.false.; p%nstophint=.true.; p%nagcc=.false.; p%nhint=.false.
        p%fmaskact=.false.; p%showharmonics=.false.
        p%lft8lowth=(nsens.ge.1); p%lft8subpass=(nsens.ge.2)
        p%ltxing=.false.; p%lhidetest=.false.; p%lhidetelemetry=.false.; p%lhideft8dupes=.false.
        p%lhound=.false.; p%lhidehash=.false.; p%lcommonft8b=.true.; p%lmycallstd=.true.
        p%lhiscallstd=.true.; p%lapmyc=.false.; p%lmodechanged=.true.; p%lbandchanged=.true.
        p%lenabledxcsearch=.false.; p%lwidedxcsearch=.false.; p%lmultinst=.false.
        p%lskiptx1=.false.; p%lforcesync=.false.; p%learlystart=.false.
        call multimode_decoder(p)
        call flush(6)
     end select
     k=k+1
  enddo
end program ft8bench
